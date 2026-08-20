"""Khmer G2P v1 — ByT5-small on the UNGEGN word pairs.

Replaces the legacy crystalseq transformer (net-500-epochs.pth, no
held-out eval) with a modern recipe and the FIRST measured number:
word accuracy + CER on the fixed 895-word test split.

Data: secryst-datasets:/khmer-translit/{train,val,test}.jsonl
(16,120 / 895 / 895 {"src","tgt"} word pairs).

Usage:
    modal run --detach train_khmer_g2p.py
"""

from __future__ import annotations

import json
from pathlib import Path

import modal

datasets_volume = modal.Volume.from_name("secryst-datasets", create_if_missing=True)
checkpoints_volume = modal.Volume.from_name("secryst-checkpoints", create_if_missing=True)

RUN = "khmer_g2p_byt5/run-001"
EPOCHS = 30

image = (
    modal.Image.debian_slim(python_version="3.11")
    .pip_install(
        "torch==2.5.1",
        "transformers==4.46.3",
        "accelerate>=1.1.0",
        "editdistance",
        "tqdm",
    )
    .workdir("/opt/secryst")
    .env({"PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True"})
)

app = modal.App("secryst-khmer-g2p", image=image)


def _load(path: str) -> list[tuple[str, str]]:
    pairs = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        row = json.loads(line)
        src, tgt = (row.get("src") or "").strip(), (row.get("tgt") or "").strip()
        if src and tgt:
            pairs.append((src, tgt))
    return pairs


@app.function(
    gpu="A10G",
    timeout=6 * 60 * 60,
    volumes={"/datasets": datasets_volume, "/checkpoints": checkpoints_volume},
)
def train() -> dict:
    import torch
    from torch.utils.data import Dataset
    from transformers import (
        AutoModelForSeq2SeqLM,
        AutoTokenizer,
        DataCollatorForSeq2Seq,
        Seq2SeqTrainer,
        Seq2SeqTrainingArguments,
        TrainerCallback,
    )

    datasets_volume.reload()
    checkpoints_volume.reload()

    done_marker = Path("/checkpoints") / RUN / "EVAL_DONE"
    if done_marker.exists():
        return {"run": RUN, "status": "already-done"}

    train_pairs = _load("/datasets/khmer-translit/train.jsonl")
    val_pairs = _load("/datasets/khmer-translit/val.jsonl")
    test_pairs = _load("/datasets/khmer-translit/test.jsonl")
    print(f"[data] train={len(train_pairs)} val={len(val_pairs)} test={len(test_pairs)}", flush=True)

    tokenizer = AutoTokenizer.from_pretrained("google/byt5-small")
    model = AutoModelForSeq2SeqLM.from_pretrained("google/byt5-small")

    class PairDataset(Dataset):
        def __init__(self, rows: list[tuple[str, str]]) -> None:
            self.rows = rows

        def __len__(self) -> int:
            return len(self.rows)

        def __getitem__(self, idx: int) -> dict:
            src, tgt = self.rows[idx]
            inputs = tokenizer(src, truncation=True, max_length=256)
            labels = tokenizer(tgt, truncation=True, max_length=256)
            inputs["labels"] = labels["input_ids"]
            return inputs

    class VolumeCommitCallback(TrainerCallback):
        def on_save(self, args, state, control, **kwargs):
            try:
                checkpoints_volume.commit()
            except Exception as e:
                print(f"[volume] commit failed: {e}", flush=True)

    args = Seq2SeqTrainingArguments(
        output_dir="/checkpoints/" + RUN,
        num_train_epochs=EPOCHS,
        per_device_train_batch_size=64,
        per_device_eval_batch_size=64,
        bf16=True,
        learning_rate=3e-4,
        lr_scheduler_type="cosine",
        warmup_steps=100,
        weight_decay=0.01,
        max_grad_norm=1.0,
        seed=42,
        save_strategy="epoch",
        eval_strategy="epoch",
        save_total_limit=1,
        load_best_model_at_end=True,
        metric_for_best_model="eval_loss",
        greater_is_better=False,
        logging_steps=20,
        report_to=[],
        dataloader_num_workers=2,
    )
    trainer = Seq2SeqTrainer(
        model=model,
        args=args,
        train_dataset=PairDataset(train_pairs),
        eval_dataset=PairDataset(val_pairs),
        data_collator=DataCollatorForSeq2Seq(tokenizer=tokenizer, model=model, label_pad_token_id=-100),
        callbacks=[VolumeCommitCallback()],
    )

    import glob

    latest = sorted(glob.glob(f"/checkpoints/{RUN}/checkpoint-*"), key=lambda p: int(p.rsplit("-", 1)[1]))
    trainer.train(resume_from_checkpoint=latest[-1] if latest else None)

    best = Path("/checkpoints") / RUN / "best"
    best.mkdir(parents=True, exist_ok=True)
    trainer.save_model(str(best))
    tokenizer.save_pretrained(str(best))
    checkpoints_volume.commit()

    import editdistance

    device = next(trainer.model.parameters()).device
    trainer.model.eval()

    def evaluate(name: str, beam: int) -> dict:
        preds: list[str] = []
        with torch.no_grad():
            for i in range(0, len(test_pairs), 64):
                chunk = test_pairs[i : i + 64]
                enc = tokenizer(
                    [s for s, _ in chunk], return_tensors="pt", padding=True, truncation=True, max_length=256
                ).to(device)
                with torch.autocast("cuda", torch.bfloat16):
                    gen = trainer.model.generate(**enc, max_new_tokens=256, num_beams=beam)
                preds.extend(tokenizer.batch_decode(gen, skip_special_tokens=True))
        total_ed = total_len = exact = 0
        for (_, tgt), pred in zip(test_pairs, preds):
            total_ed += editdistance.eval(pred.strip(), tgt)
            total_len += len(tgt)
            exact += int(pred.strip() == tgt)
        cer = total_ed / max(1, total_len)
        acc = exact / len(test_pairs)
        print(f"[eval:{name}] CER={cer:.4f} word_acc={acc:.4f} n={len(test_pairs)}", flush=True)
        return {"cer": cer, "word_acc": acc, "beam": beam, "n": len(test_pairs)}

    results = {"greedy": evaluate("greedy", 1), "beam4": evaluate("beam4", 4)}
    (Path("/checkpoints") / RUN / "eval.json").write_text(
        json.dumps(results, indent=2), encoding="utf-8")
    checkpoints_volume.commit()

    done_marker.touch()
    checkpoints_volume.commit()
    return {"run": RUN, **results}


@app.local_entrypoint()
def main():
    train.remote()
