# interscript-ml-train

Training monorepo for the Interscript ML teachers — the producer side of
the [interscript-ml contract](https://github.com/interscript/interscript-ml)
(models.yaml index, IMF v1, golden sets). Students distilled here ship
through the crystal family: [secryst](https://www.secryst.org) (Ruby,
Python, TypeScript).

| dir | language work | current teacher of record |
|---|---|---|
| `arabic/` | Arabic diacritization + Hebrew vocalization (s43/s45), papers, blog, distillation contract | r5 (2.68/1.60 DER SadeedDiac-25); r6 morph-aux in flight |
| `persian/` | Persian G2P + diacritization (HomoRich, SentenceBench) | v1 (77.34% HA ezafe-norm) |
| `urdu/` | Urdu G2P + diacritization | 14.77% CER baseline |

## Lineage

Each directory carries its full git history from its origin repo
(merged with unrelated histories after `git filter-repo
--to-subdirectory-filter`):

- `arabic/` ← interscript/rababa
- `persian/` ← interscript/rababa-farsi
- `urdu/` ← interscript/rababa-urdu

The origin repos remain as archived references; new training work lands
here. Run IDs, verdicts, and the no-LLM-teacher rule: `arabic/docs/RESULTS.md`.
