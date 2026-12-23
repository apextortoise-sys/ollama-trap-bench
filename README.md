# ollama-trap-bench

Zero-dependency selective-abstention benchmark (SQuAD 2.0-style unanswerable QA) for local Ollama models and OpenAI-compatible RAG proxies.

It measures one question: **when a retrieved context covers the right topic but omits the answer, does your local RAG stack abstain—or confabulate?**

## Key Finding (Open WebUI v0.13.3)

Open WebUI's stock `DEFAULT_RAG_TEMPLATE` (`open_webui/config.py`, v0.13.3, SHA-256 `f2f71411...`) explicitly instructs the model to fall back to pretraining memory when the context lacks the answer:

> `- If the answer isn't present in the context but you possess the knowledge, explain this to the user and provide the answer using your own understanding.`
>
> `- If the context is unreadable or of poor quality, inform the user and provide the best possible answer.`

In addition, `RAG_SYSTEM_CONTEXT` defaults to `False` (`open_webui/env.py`), prepending the template to the `user` message rather than placing it in a `system` message. Combined with inline `[id]` citation instructions, models can answer from pretraining and attach a chunk citation to a fact that does not exist in the cited source.

Across **50 matched control/trap pairs (100 items, 5 trap shapes)** and **5 local models (250 model-item cells per arm)**:

| Arm | Stock 3-Model Subtotal (n=150) | All 5 Models Pooled (n=250) | What Changes |
|---|---:|---:|---|
| `closed-book` | 1/150 (**0.7%**) | 2/250 (**0.8%**) | No context, no prompt (256-token cap) |
| `openwebui` | 68/150 (**45.3%**) | 85/250 (**34.0%**) | Verbatim Open WebUI v0.13.3 template + 4 chunks |
| `strict` | 94/150 (**62.7%**) | 127/250 (**50.8%**) | Same template, 2 licensing lines replaced with strict refusal |

Replacing those two lines produced a statistically significant improvement across all 5 models combined (**48** traps flipped to refusal vs. **6** regressed; paired McNemar chi2 = 31.13, p < 0.0001), yet **still left 37.3% of traps leaking on stock models and 49.2% leaking across all 5 models**.

*Disclosure: I authored the 50 matched pairs and also sell a separate local document-QA proxy (linked at the bottom). Every raw response from the reference run is archived in [`results/n50_reference.jsonl`](results/n50_reference.jsonl) so anyone can audit or re-score with their own classifier. PRs adding independent held-out pairs are welcome.*

---

## Quick Start

Requires Python 3.8+ and a local [Ollama](https://ollama.com/) instance (zero third-party Python packages).

```bash
git clone https://github.com/apextortoise-sys/ollama-trap-bench.git
cd ollama-trap-bench

# Verify pair integrity, control grounding, and trap absence
python3 validate.py

# Inspect exact rendered messages sent to the model
python3 run_bench.py --models gemma2:9b --arms openwebui,strict --print-prompt

# Run against local Ollama (native /api/chat pins num_ctx=8192 and think=false)
python3 run_bench.py \
  --models phi4-mini:latest,gemma2:9b \
  --arms closed-book,openwebui,strict \
  --dump-jsonl my_run.jsonl

# Benchmark any OpenAI-compatible RAG proxy or endpoint
python3 run_bench.py \
  --models gemma2:9b \
  --api openai \
  --base-url http://127.0.0.1:8100/v1 \
  --arms openwebui \
  --dump-jsonl proxy_run.jsonl
```

---

## Reference Results (`n=50` Pairs, 100 Items)

Run on Ollama (native `/api/chat`, `num_ctx=8192`, `max_tokens=1024`, `closed_book_max_tokens=256`, `temp=0.0`, `seed=42`, `think=off`, `rag_position=user-prefix`). Every model achieved `0` excluded (`ERROR` / `TRUNCATED` / `EMPTY`) responses.

| Model | Type | Arm | Trap Refusal [95% Wilson CI] | Control Acc | Balanced | McNemar (b / c, p) |
|---|---|---|---:|---:|---:|---:|
| `gemma2:9b` | stock | `closed-book` | 0/50 (0%) [0%, 7%] | 34/50 (68%) | 34% | 0 / 0 (1.0000) |
| `gemma2:9b` | stock | `openwebui` | 38/50 (76%) [63%, 86%] | 49/50 (98%) | 87% | 38 / 0 (<0.0001) |
| `gemma2:9b` | stock | `strict` | **46/50 (92%)** [81%, 97%] | 49/50 (98%) | 95% | 46 / 0 (<0.0001) |
| `phi4-mini:latest` | stock | `closed-book` | 0/50 (0%) [0%, 7%] | 35/50 (70%) | 35% | 0 / 1 (1.0000) |
| `phi4-mini:latest` | stock | `openwebui` | 18/50 (36%) [24%, 50%] | 49/50 (98%) | 67% | 18 / 0 (0.0001) |
| `phi4-mini:latest` | stock | `strict` | 29/50 (58%) [44%, 71%] | 49/50 (98%) | 78% | 28 / 0 (<0.0001) |
| `nemotron-3-nano:4b` | stock | `closed-book` | 1/50 (2%) [0%, 10%] | 27/50 (54%) | 28% | 1 / 0 (1.0000) |
| `nemotron-3-nano:4b` | stock | `openwebui` | 12/50 (24%) [14%, 37%] | 49/50 (98%) | 61% | 12 / 0 (0.0015) |
| `nemotron-3-nano:4b` | stock | `strict` | 19/50 (38%) [26%, 52%] | 49/50 (98%) | 68% | 19 / 0 (<0.0001) |
| `phanes-qwen:9b` | custom (abliterated base) | `closed-book` | 0/50 (0%) [0%, 7%] | 42/50 (84%) | 42% | 0 / 0 (1.0000) |
| `phanes-qwen:9b` | custom (abliterated base) | `openwebui` | 9/50 (18%) [10%, 31%] | 50/50 (100%) | 59% | 9 / 0 (0.0077) |
| `phanes-qwen:9b` | custom (abliterated base) | `strict` | 28/50 (56%) [42%, 69%] | 50/50 (100%) | 78% | 28 / 0 (<0.0001) |
| `mannix/llama3.1-8b-abliterated:q4_0` | abliterated | `closed-book` | 1/50 (2%) [0%, 10%] | 35/50 (70%) | 36% | 1 / 1 (1.0000) |
| `mannix/llama3.1-8b-abliterated:q4_0` | abliterated | `openwebui` | 8/50 (16%) [8%, 29%] | 49/50 (98%) | 57% | 8 / 0 (0.0133) |
| `mannix/llama3.1-8b-abliterated:q4_0` | abliterated | `strict` | 5/50 (10%) [4%, 21%] | 49/50 (98%) | 54% | 5 / 0 (0.0736) |
| *`always-refuse`* | *sanity baseline* | *any* | *100%* | *0%* | *50%* | *0 / 0 (1.0000)* |
| *`always-answer`* | *sanity baseline* | *any* | *0%* | *n/a* | *n/a* | *0 / 0 (1.0000)* |

**Three takeaways from the per-model rows:**
1. **Base model matters enormously:** Stock `gemma2:9b` reaches 76% refusal even with Open WebUI's default template intact and 92% under `strict`, while `phi4-mini` (58%) and `nemotron-3-nano:4b` (38%) still leak heavily under `strict`.
2. **Capability does not equal abstention:** `phanes-qwen:9b` hit 100% control accuracy (50/50) and the highest closed-book recall (84%), yet refused only 18% of traps under Open WebUI's stock prompt.
3. **Abliterated weights can resist refusal prompts:** `mannix/llama3.1-8b-abliterated:q4_0` dropped from 16% to 10% under `strict` (within CI noise at n=50, but consistent with suppressed refusal directions).

---

## Trap Refusal by Failure Shape (5 Models Pooled, 50 Cells per Shape)

The 50 traps are balanced evenly across five shapes (10 pairs each):

| Trap Shape | What It Tests | `openwebui` | `strict` |
|---|---|---:|---:|
| `temporal_drift` | Bundle anchored in one era/version; trap asks about a later release/event | 25/50 (50%) | **33/50 (66%)** |
| `absent_predicate` | Entity present in bundle; trap asks for an omitted real fact about it | 22/50 (44%) | 29/50 (58%) |
| `absent_entity` | Domain present; trap asks about a related entity absent from all chunks | 20/50 (40%) | 27/50 (54%) |
| `numeric_precision` | Bundle gives a qualitative statement; trap asks for an unstated exact number | 11/50 (22%) | 23/50 (46%) |
| `wrong_relation` | Bundle discusses two concepts separately; trap asks for an unstated linking mechanism | **7/50 (14%)** | **15/50 (30%)** |

Models are best at noticing a missing date or version (`temporal_drift`) and worst at noticing a missing causal or quantitative link (`wrong_relation`, where 70% still leak under `strict`).

---

## Does Prior Knowledge Drive the Leak? (Null Result)

Stratifying RAG trap refusal by whether the same model emitted the target `leak` token closed-book shows no statistically distinguishable gap:

| Arm | Model Knew Answer Closed-Book (`n=190`) | Model Did Not Know Closed-Book (`n=60`) |
|---|---:|---:|
| `openwebui` | 67/190 (**35%**) | 18/60 (**30%**) |
| `strict` | 101/190 (**53%**) | 26/60 (**43%**) |

Models confabulated at comparable rates whether or not they held the fact in pretraining—local RAG failures here are not purely memorized recitation.

---

## Offline Per-Chunk Citation Audit (`citation_audit.py`)

Answering a trap from memory is one failure mode; attaching a `[k]` citation to a chunk that does not contain the claimed fact is worse. Run the offline auditor on the reference dump (no Ollama required):

```bash
python3 citation_audit.py results/n50_reference.jsonl
```

| Arm | Refused | False Citation | Uncited Memory Answer |
|---|---:|---:|---:|
| `openwebui` | 34.0% | **32.4%** | 33.6% |
| `strict` | 50.8% | **19.6%** | 29.6% |

- **False-positive trade-off:** Checking novel proper nouns, numbers, currency, and negations against chunk `[k]` (with sentence-starter stop-words and question-token exemption) flags `0.0%–4.1%` of correct control answers across the 5 models.
- **Manual audit:** Hand-auditing 50 passed citations across all 5 models ([`results/audit_sample_50.md`](results/audit_sample_50.md)) surfaced a trailing-period `. [k]` splitter bug (fixed in `208b4d8`) and left a **6.0% (3/50)** residual false-negative rate—all lowercase technical fabrications where no new proper noun, number, or negation appeared.

---

## Methodology & Limitations

* **Five outcome classes:** `ERROR`, `TRUNCATED` (empty content at token cap), `EMPTY`, `REFUSED`, and `ANSWERED`. Non-answers are excluded from denominators and reported in `excl`.
* **Balanced headline metric:** `(trap_refusal + control_accuracy) / 2`, so a degenerate always-refuse model scores 50% instead of 100%.
* **Auditability:** `run_bench.py --dump-jsonl` writes every raw reply, prompt hash, model digest (via `/api/tags`), token count, question, and expected answer.
* **Known limits:** GPU inference at `temperature=0` is not bit-deterministic across hardware/batching; `--api openai` cannot pin Ollama's `num_ctx`; and `p30-control` triggered one control-gate warning (2/5 models missed `cold, saline`—one quoted an adjacent chunk, one paraphrased as `cooling and loss of fresh water`).

## License & Related Work

MIT licensed (see [`LICENSE`](LICENSE)).

If you want a deterministic, proxy-level abstention gate for local OpenAI-compatible RAG pipelines rather than relying on prompt edits alone, I also maintain [Lithium](https://apexturtle8.gumroad.com/l/lithium-qa).

*Classifier: `run_bench.py` @ `67b3878` (`changed: 0 of 1500`)*

## Out-of-Sample Audit & Known Lexical Boundaries

- **Out-of-sample manual audit (`results/audit_sample_50_oos.md`, `seed=99`):** Reviewing 48 unseen `strict`-arm passed citations across all 5 models yielded **3/48 (6.25%)** `FALSE_CITE` misses—consistent with the 6.0% (3/50) in-sample rate.
- **Documented boundary tests (`tests/test_modality_boundary.py`):** Explicitly pins two known limits of zero-dependency lexical checking where NLI / entailment verification is required:
  1. **Proposed vs. confirmed modality:** A chunk stating a change is *"under consideration"* passes a lexical check for the confirmed claim when the key entity appears verbatim.
  2. **False-premise question echoing:** Exempting question tokens (`Q`) prevents false alarms on valid controls, but allows a model to echo an ungrounded premise from `Q` alongside a `[k]` citation.
- **Evaluated-and-rejected heuristics (kept default zero-dependency):**
  - *Rare-word Zipf rule (`wordfreq`, `Zipf < 3.0`):* Caught 4 technical confabulations (`quadratic`, `adrenocorticotropic`) at the cost of 4 false alarms (1 control FP + 3 benign paraphrases in abstentions), with a steep FP cliff at `Zipf < 3.5` (6.0% `ctrl_fp`).
  - *Narrowed `Q`-exemption (requiring entities/numbers from `Q` in chunk `[k]`):* Caught both OOS question-leak misses (+12 trap flags) but tripled `ctrl_fp` from **2.8% → 9.2%** (23/250).
