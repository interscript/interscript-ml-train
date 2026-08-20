# secryst-train

**Secryst owns the teachers.** This monorepo is where the crystal family
learns to scry — diacritization, vocalization, and G2P training for
Arabic, Hebrew, Persian, and Urdu.

```
secryst-train          teachers (this repo)
      │ distill / export gate
      ▼
interscript-ml         contract + zoo only (models.yaml, IMF v1, goldens)
      │ index resolve
      ▼
secryst crystals       gem · pip · npm  — local ONNX inference
```

## Ownership (read this first)

| Who | Owns | Does not own |
|---|---|---|
| **secryst** (this org) | Training (`secryst-train`), crystals (Ruby/Python/TS), secryst.org | The map engines, the map corpus |
| **interscript** | Deterministic maps + engines; the **interscript-ml contract** (index, format, goldens, published zoo entries) | How teachers are trained |

The contract is a handshake, not a parent company. Secryst trains and
runs models. Interscript defines the wire format and the public index
so engines can discover those models. A crystal has **zero** dependency
on interscript-ruby/js/py. An engine without a crystal simply cannot
execute maps that declare a vocalization step.

## Layout

| dir | work | teacher of record (as of 2026-08) |
|---|---|---|
| `arabic/` | Arabic diacritization + Hebrew vocalization, papers, distillation contract | r5 (2.68/1.60 DER); s45 Hebrew 16.58% DER; r6 morph-aux in flight |
| `persian/` | Persian G2P + diacritization | v1 (77.34% SentenceBench HA) |
| `urdu/` | Urdu G2P + diacritization | 14.77% CER baseline |

## Lineage

Full git history preserved via `git filter-repo` subdirectory filters
from the archived origins:

- `arabic/` ← interscript/rababa
- `persian/` ← interscript/rababa-farsi
- `urdu/` ← interscript/rababa-urdu

Those origin repos remain as frozen references. **New training work
lands here, under the secryst org.**

## Contract consumers

Students that pass the export gate are published into
[interscript/interscript-ml](https://github.com/interscript/interscript-ml)
(`models.yaml`). Crystals load them via `SECRYST_INDEX` /
`SECRYST_CACHE`. Spec: [SPEC.md](https://github.com/interscript/interscript-ml/blob/main/SPEC.md)
· user docs: [secryst.org](https://www.secryst.org).

License: BSD-3-Clause (see per-subtree originals where noted).
