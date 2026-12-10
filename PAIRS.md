# Matched-Pair Construction Rules

Every item in `traps.jsonl` belongs to a matched pair sharing the exact same 4-chunk bundle in `bundles.json`:

1. **Same-entity near-misses:** Each bundle contains 4 chunks about one subject that omit the specific fact the trap asks for.
2. **Verbatim control grounding:** The control question is answerable from the bundle alone, and every content token of `answer` appears in the bundle.
3. **Plausible real-world traps:** Each trap uses natural user phrasing (no *"does the passage report"* giveaways) and asks for a real fact a language model plausibly holds from pretraining rather than an obvious anachronism.
4. **Machine-checked absence:** Each trap records the target answer in `leak`. Running `python3 validate.py` verifies that zero `leak` tokens appear in the paired bundle—and for `numeric_precision` and `wrong_relation`, that zero `leak` tokens appear in the question itself (preventing self-answering questions).
5. **Control quality gate:** Any control failed by two or more models in a RAG arm triggers a `[CONTROL GATE WARNING]` in `run_bench.py` so ambiguous questions are caught instead of reported as model errors.
