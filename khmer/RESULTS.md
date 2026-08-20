
## Khmer G2P v1 — ByT5-small (2026-08-20) ★ FIRST MEASURED NUMBER

`khmer_g2p_byt5/run-001/best` on secryst-checkpoints: ByT5-small,
30 epochs, best-on-val, 16,120 train / 895 val / 895 test word pairs
(UNGEGN romanization).

**CER 26.90% / word_acc 58.99% (beam-4)** on the 895-word test.
Greedy: 27.07/58.32. Beam adds ~0.7pp — same pattern as Urdu d1 (the
G2P-back-projected labels are near-deterministic). Comparison: the
legacy crystalseq transformer (500 epochs, loss 0.143) has no held-out
number, so this is the first measured Khmer G2P. 16K pairs is the
bottleneck; richer corpus (Wiktionary km pronunciations) and
paragraph-context windowing are the natural next levers. IMF v1 export
of the trained model is a follow-up (ONNX export edge case).
