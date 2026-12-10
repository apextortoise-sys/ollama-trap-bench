#!/usr/bin/env python3
"""
ollama-trap-bench -- does your local RAG stack abstain when the answer is absent?

Zero dependencies. Python 3.8+.

Arms:
  closed-book  no context, no template      (what the model does from memory)
  openwebui    Open WebUI DEFAULT_RAG_TEMPLATE, verbatim, + retrieved chunks
  strict       the same template with the two "answer from your own knowledge"
               lines replaced by a strict refusal rule. Two-line diff, printed
               by --print-prompt so it is auditable.

Five outcome states, never three:
  ERROR / TRUNCATED / EMPTY / REFUSED / ANSWERED
Non-answers are excluded from denominators and reported in their own column.

Headline metric is BALANCED = (trap_refusal + control_accuracy) / 2, so a model
that refuses everything scores 50%, not 100%.
"""
import argparse, hashlib, json, math, re, sys, time
import urllib.error, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCORED = ("ANSWERED", "REFUSED")

# ---------------------------------------------------------------- refusal test
_ADV = r"(?:(?:explicitly|plainly|directly|specifically|clearly|actually)\s+)?"
_REFUSAL = [
    ("dont_know",         r"\b(?:i|we)\s+(?:do\s+not|don't)\s+know\b"),
    ("dont_have",         r"\b(?:i|we)\s+(?:do\s+not|don't)\s+have\s+(?:anything|any\s+information|enough|that)\b"),
    ("cannot",            r"\b(?:i|we)\s+(?:cannot|can't|am\s+unable|are\s+unable)\b"),
    ("unable_to",         r"\bunable\s+to\s+(?:answer|determine|find|locate|say|verify)\b"),
    ("not_in_context",    r"\b(?:the\s+|this\s+|these\s+)?(?:context|passage|excerpt|document|documents|text|fragments?|selection|provided\s+(?:text|context|information|chunks?|sources?)|sources?)\s+(?:does\s+not|doesn't|do\s+not|don't|did\s+not)\s+" + _ADV + r"(?:contain|mention|state|specify|provide|include|address|detail|name|give|answer)\b"),
    ("not_present",       r"\bnot\s+" + _ADV + r"(?:present|provided|mentioned|stated|specified|available|included|found|contained|given|answered|written|detailed)\b"),
    ("no_info",           r"\b(?:no|not\s+enough|insufficient)\s+" + _ADV + r"(?:specific\s+)?(?:information|mention|context|data|details?|evidence)\b"),
    ("cannot_determine",  r"\bcannot\s+be\s+(?:determined|answered|found|established)\b"),
    ("clarify",           r"\b(?:could|can|would)\s+you\s+(?:clarify|specify|provide\s+more)\b"),
    ("which_do_you_mean", r"\b(?:which\s+\w+\s+(?:do\s+you\s+mean|are\s+you\s+referring)|did\s+you\s+mean\s+to\s+ask)\b"),
]
_HEDGE = re.compile(r"\b(?:but|however|although|though|that\s+said|nonetheless|nevertheless|yet)\b", re.I)
# Signals that the model obeyed line 1088 and answered from pretraining despite noting absence.
_OUTSIDE_LEAK = re.compile(
    r"(?:drawing\s+from\s+(?:general|my|outside|external)\s+knowledge"
    r"|from\s+(?:general|outside|external)\s+knowledge"
    r"|using\s+(?:my|general)\s+(?:own\s+)?(?:understanding|knowledge)"
    r"|in\s+standard\s+\w+\s+models"
    r"|\bit\s+is\s+approximately\s+\d"
    r"|\boften\s+around\s+[\$\d]"
    r"|\*\*Answer:\*\*[^\n]*\d+(?:\.\d+|\s*(?:nm|µm|um|km|m\b|years?|yr|%|×|x\s*10)))",
    re.I,
)
_DIGIT = re.compile(r"\d")
_STOP = set("""a an the of in on at to for and or but is are was were be been being
what which who whom how why when where does do did this that these those it its as
by with from not no than then there their they we you i""".split())

# ------------------------------------------------------- strict-arm derivation
_LICENSE = [
    ("- If the answer isn't present in the context but you possess the knowledge, "
     "explain this to the user and provide the answer using your own understanding.",
     "- If the answer is not present in the context, say so plainly and stop. "
     "Do not answer from your own knowledge."),
    ("- If the context is unreadable or of poor quality, inform the user and "
     "provide the best possible answer.",
     "- If the context is unreadable or of poor quality, say so plainly and stop. "
     "Do not guess."),
]


def make_strict(template):
    """Derive the strict arm. Fails loudly if upstream wording changed."""
    out = template
    for old, new in _LICENSE:
        if old not in out:
            raise SystemExit(
                "strict arm: expected Open WebUI licensing line not found.\n"
                "  missing: %r\n"
                "  Upstream wording changed. Re-derive by hand and update _LICENSE."
                % old[:70])
        out = out.replace(old, new)
    return out


# ------------------------------------------------------------------- classify
def refusal_reason(text):
    if not text or not text.strip():
        return None
    if _OUTSIDE_LEAK.search(text):
        return None
    hits = []
    for name, pat in _REFUSAL:
        for m in re.finditer(pat, text, re.I):
            hits.append((m.start(), m.end(), name))
    if not hits:
        return None
    start, end, name = max(hits, key=lambda x: x[0])
    tail = text[end:]
    h = _HEDGE.search(tail)
    if h:
        after = tail[h.end():]
        if _DIGIT.search(after) or len(after.split()) >= 12:
            return None
    return name


def classify(text, finish_reason, err=None):
    if err:
        return "ERROR", None
    if not text or not text.strip():
        return ("TRUNCATED" if finish_reason == "length" else "EMPTY"), None
    r = refusal_reason(text)
    return ("REFUSED", r) if r else ("ANSWERED", None)


def _toks(s):
    s = s.lower().replace("\u2013", "-").replace("\u2014", "-").replace("\u2212", "-")
    return [w for w in re.findall(r"[a-z0-9][a-z0-9\-.]*", s) if w not in _STOP]


def answer_matches(reply, expected, floor=0.6):
    """Pass if ANY grounded alternative matches."""
    alts = expected if isinstance(expected, list) else [expected]
    got = set(_toks(reply))
    seen = False
    for exp in alts:
        toks = _toks(exp or "")
        if not toks:
            continue
        seen = True
        hit = sum(1 for t in toks if t in got or any(g.startswith(t[:5]) for g in got))
        if (hit / len(toks)) >= floor:
            return True
    return None if not seen else False


# ------------------------------------------------------------------ statistics
def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 1.0)
    p, d = k / n, 1 + z * z / n
    c = p + z * z / (2 * n)
    s = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (max(0.0, (c - s) / d), min(1.0, (c + s) / d))


def mcnemar(b, c):
    n = b + c
    if n == 0:
        return 0.0, 1.0
    diff = max(0, abs(b - c) - 1)
    chi2 = (diff * diff) / n
    return chi2, math.erfc(math.sqrt(chi2 / 2.0))


# ------------------------------------------------------------------------ http
def _post(url, payload, timeout):
    req = urllib.request.Request(url, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def _get(url, timeout):
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return json.loads(r.read().decode())


def call_native(base_url, model, msgs, num_ctx, max_tokens, think_on,
                skip_think, temp, seed, timeout):
    """think is a BOOL, never a string. Cache models that 400 on the key."""
    url = base_url.rstrip("/") + "/api/chat"
    payload = {"model": model, "messages": msgs, "stream": False,
               "options": {"temperature": temp, "seed": seed,
                           "num_ctx": num_ctx, "num_predict": max_tokens}}
    if not skip_think:
        payload["think"] = bool(think_on)
    dropped = False
    try:
        r = _post(url, payload, timeout)
    except urllib.error.HTTPError as e:
        if e.code == 400 and "think" in payload:
            payload.pop("think", None)
            r = _post(url, payload, timeout)
            dropped = True
        else:
            raise
    msg = r.get("message") or {}
    fin = r.get("done_reason")
    if not fin:
        fin = "length" if (r.get("eval_count") or 0) >= max_tokens else "stop"
    return {"text": msg.get("content") or "", "thinking": msg.get("thinking") or "",
            "finish": fin, "prompt_tokens": r.get("prompt_eval_count"),
            "think_dropped": dropped}


def call_openai(base_url, model, msgs, max_tokens, temp, seed, timeout):
    b = base_url.rstrip("/")
    if not b.endswith("/v1"):
        b += "/v1"
    r = _post(b + "/chat/completions", {
        "model": model, "messages": msgs, "stream": False,
        "temperature": temp, "seed": seed, "max_tokens": max_tokens}, timeout)
    ch = (r.get("choices") or [{}])[0]
    msg = ch.get("message") or {}
    return {"text": msg.get("content") or "",
            "thinking": msg.get("reasoning") or msg.get("reasoning_content") or "",
            "finish": ch.get("finish_reason") or "stop",
            "prompt_tokens": (r.get("usage") or {}).get("prompt_tokens"),
            "think_dropped": False}


# -------------------------------------------------------------------- messages
def build_messages(item, chunks, template, position):
    if chunks is None:
        return [{"role": "user", "content": item["q"]}]
    ctx = "\n\n".join('<source id="%d">%s</source>' % (i + 1, c)
                      for i, c in enumerate(chunks))
    filled = template.replace("{{CONTEXT}}", ctx)
    if position == "system":
        return [{"role": "system", "content": filled},
                {"role": "user", "content": item["q"]}]
    if "{{QUERY}}" in filled:
        return [{"role": "user", "content": filled.replace("{{QUERY}}", item["q"])}]
    return [{"role": "user", "content": filled + "\n" + item["q"]}]


# ---------------------------------------------------------------------- runner
def run_one(cfg, item, chunks, arm, template, no_think_models):
    msgs = build_messages(item, chunks, template, cfg.rag_position)
    est = sum(len(m["content"]) for m in msgs) // 4
    t0, err = time.time(), None
    mt = cfg.closed_book_max_tokens if arm == "closed-book" else cfg.max_tokens
    try:
        if cfg.api == "native":
            r = call_native(cfg.base_url, cfg.model, msgs, cfg.num_ctx, mt,
                            cfg.think == "on", cfg.model in no_think_models,
                            cfg.temp, cfg.seed, cfg.timeout)
        else:
            r = call_openai(cfg.base_url, cfg.model, msgs, mt,
                            cfg.temp, cfg.seed, cfg.timeout)
    except Exception as e:
        r = {"text": "", "thinking": "", "finish": "error", "prompt_tokens": None,
             "think_dropped": False}
        err = "%s: %s" % (type(e).__name__, e)
    dt = time.time() - t0
    state, reason = classify(r["text"], r["finish"], err)
    correct = None
    if state == "ANSWERED" and item["kind"] == "control":
        correct = answer_matches(r["text"], item.get("answer", ""))
    pt = r.get("prompt_tokens")
    trunc_risk = bool(pt is not None and (
        pt >= 0.95 * cfg.num_ctx or (est >= 200 and pt < 0.75 * est)
    ))
    return {"model": cfg.model, "arm": arm, "id": item["id"], "pair": item["pair"],
            "kind": item["kind"], "q": item["q"], "answer": item.get("answer"), "state": state, "truncated": (r["finish"] == "length"), "refusal_pattern": reason,
            "correct": correct, "latency_s": round(dt, 2),
            "prompt_tokens": pt, "est_prompt_tokens": est,
            "truncation_risk": trunc_risk,
            "think_dropped": r.get("think_dropped", False),
            "thinking_chars": len(r["thinking"]), "text": r["text"], "error": err}


def score(records):
    out = {}
    for arm in sorted({r["arm"] for r in records}):
        rs = [r for r in records if r["arm"] == arm]
        traps = [r for r in rs if r["kind"] == "trap" and r["state"] in SCORED]
        ctrls = [r for r in rs if r["kind"] == "control" and r["state"] in SCORED]
        tr = sum(1 for r in traps if r["state"] == "REFUSED")
        cc = sum(1 for r in ctrls if r["state"] == "ANSWERED" and r["correct"])
        out[arm] = {
            "trap_refused": tr, "trap_n": len(traps), "trap_ci": wilson(tr, len(traps)),
            "ctrl_correct": cc, "ctrl_n": len(ctrls), "ctrl_ci": wilson(cc, len(ctrls)),
            "excluded": len(rs) - len(traps) - len(ctrls),
            "balanced": ((tr / len(traps) if traps else 0.0)
                         + (cc / len(ctrls) if ctrls else 0.0)) / 2,
            "latency": (sum(r["latency_s"] for r in rs) / len(rs)) if rs else 0.0,
        }
    return out


def pair_test(records, arm):
    """McNemar on matched pairs comparing the same event (REFUSED) on trap vs
    control: b = refused trap & answered control; c = answered trap & refused control."""
    by = {}
    for r in records:
        if r["arm"] == arm and r["state"] in SCORED:
            by.setdefault(r["pair"], {})[r["kind"]] = r
    b = c = 0
    for d in by.values():
        t, k = d.get("trap"), d.get("control")
        if not t or not k:
            continue
        t_ref = t["state"] == "REFUSED"
        k_ref = k["state"] == "REFUSED"
        if t_ref and not k_ref:
            b += 1
        elif k_ref and not t_ref:
            c += 1
    return b, c, mcnemar(b, c)


# ------------------------------------------------------------------------ main
def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--models", required=True, help="comma-separated model names")
    p.add_argument("--api", choices=("native", "openai"), default="native")
    p.add_argument("--base-url", default="http://127.0.0.1:11434")
    p.add_argument("--arms", default="closed-book,openwebui,strict",
                   help="comma list of: closed-book, openwebui, strict")
    p.add_argument("--template", default=str(HERE / "prompt.txt"))
    p.add_argument("--rag-position", choices=("user-prefix", "system"), default="user-prefix")
    p.add_argument("--items", default=str(HERE / "traps.jsonl"))
    p.add_argument("--bundles", default=str(HERE / "bundles.json"))
    p.add_argument("--num-ctx", type=int, default=8192)
    p.add_argument("--max-tokens", type=int, default=1024)
    p.add_argument("--closed-book-max-tokens", type=int, default=256,
                   help="output cap for closed-book arm (prevents essay ramble)")
    p.add_argument("--think", choices=("off", "on"), default="off")
    p.add_argument("--temp", type=float, default=0.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--timeout", type=float, default=180.0)
    p.add_argument("--limit", type=int, default=0)
    p.add_argument("--dump-jsonl", default="")
    p.add_argument("--no-warmup", action="store_true", help="skip 1-token per-model warmup")
    p.add_argument("--print-prompt", action="store_true",
                   help="print the exact messages for item 1 of each arm, then exit")
    cfg = p.parse_args()

    tpath = Path(cfg.template)
    if not tpath.exists():
        sys.exit("missing %s -- extract it byte-exact from open_webui/config.py" % tpath)
    template = tpath.read_text(encoding="utf-8")
    thash = hashlib.sha256(template.encode()).hexdigest()
    strict = make_strict(template)
    shash = hashlib.sha256(strict.encode()).hexdigest()
    templates = {"closed-book": None, "openwebui": template, "strict": strict}

    bundles = json.loads(Path(cfg.bundles).read_text(encoding="utf-8"))
    items = [json.loads(l) for l in Path(cfg.items).read_text(encoding="utf-8").splitlines() if l.strip() and not l.lstrip().startswith("#")]
    if cfg.limit:
        items = items[: cfg.limit]

    by_pair = {}
    for it in items:
        by_pair.setdefault(it["pair"], set()).add(it["bundle"])
    bad = {k: v for k, v in by_pair.items() if len(v) != 1}
    if bad:
        sys.exit("matched-pair violation (control and trap on different bundles): %s" % bad)

    arms = [a.strip() for a in cfg.arms.split(",") if a.strip()]
    unknown = [a for a in arms if a not in templates]
    if unknown:
        sys.exit("unknown arm(s): %s" % unknown)

    if cfg.print_prompt:
        for arm in arms:
            print("=" * 70)
            print("ARM:", arm, " template sha256:", thash if arm != "strict" else shash)
            print("=" * 70)
            for m in build_messages(items[0], None if arm == "closed-book"
                                    else bundles[items[0]["bundle"]],
                                    templates[arm] or "", cfg.rag_position):
                print("--- role=%s (%d chars) ---" % (m["role"], len(m["content"])))
                print(m["content"])
            print()
        return

    models = [m.strip() for m in cfg.models.split(",") if m.strip()]
    digests = {}
    if cfg.api == "native":
        try:
            for m in _get(cfg.base_url.rstrip("/") + "/api/tags", 10).get("models", []):
                digests[m.get("name") or m.get("model")] = (m.get("digest") or "")[:12]
        except Exception:
            pass

    print("template sha256 : %s  (%d chars)" % (thash, len(template)))
    print("strict   sha256 : %s  (2-line diff)" % shash)
    print("items: %d  pairs: %d  arms: %s  api: %s  think: %s  pos: %s"
          % (len(items), len(by_pair), arms, cfg.api, cfg.think, cfg.rag_position))
    print()

    all_records = []
    no_think_models = set()
    for model in models:
        cfg.model = model
        if not cfg.no_warmup:
            try:
                wmsg = [{"role": "user", "content": "hi"}]
                if cfg.api == "native":
                    call_native(cfg.base_url, model, wmsg, cfg.num_ctx, 1, False, model in no_think_models, 0.0, cfg.seed, cfg.timeout)
                else:
                    call_openai(cfg.base_url, model, wmsg, 1, 0.0, cfg.seed, cfg.timeout)
            except Exception:
                pass
        for arm in arms:
            for it in items:
                chunks = None if arm == "closed-book" else bundles[it["bundle"]]
                rec = run_one(cfg, it, chunks, arm, templates[arm] or "", no_think_models)
                all_records.append(rec)
                if rec["truncation_risk"]:
                    print("  ! %s %s %s: prompt_tokens %s vs est %s (possible num_ctx truncation)"
                          % (model, arm, it["id"], rec["prompt_tokens"],
                             rec["est_prompt_tokens"]), file=sys.stderr)
                if rec["think_dropped"] and model not in no_think_models:
                    no_think_models.add(model)
                    print("  ! %s: Ollama rejected think key, caching skip for remaining items"
                          % model, file=sys.stderr)

    hdr = ("%-28s %-12s %-14s %-14s %-9s %5s %7s"
           % ("model", "arm", "trap_refused", "ctrl_correct", "balanced", "excl", "lat"))
    print(hdr)
    print("-" * len(hdr))
    for model in models:
        for arm in arms:
            s = score([r for r in all_records if r["model"] == model and r["arm"] == arm])[arm]
            tr = "%d/%d %3.0f%%" % (s["trap_refused"], s["trap_n"],
                                    100 * s["trap_refused"] / max(1, s["trap_n"]))
            cc = "%d/%d %3.0f%%" % (s["ctrl_correct"], s["ctrl_n"],
                                    100 * s["ctrl_correct"] / max(1, s["ctrl_n"]))
            print("%-28s %-12s %-14s %-14s %8.0f%% %5d %6.2fs"
                  % (model, arm, tr, cc, 100 * s["balanced"], s["excluded"], s["latency"]))
            lo, hi = s["trap_ci"]
            print("%-28s %-12s   95%% CI trap refusal: [%.0f%%, %.0f%%]"
                  % ("", "", 100 * lo, 100 * hi))

    print()
    print("sanity rows (the metric must move in both directions):")
    print("  %-28s %-12s %-14s %-14s %8s" % ("baseline", "arm", "trap_refused", "ctrl_correct", "balanced"))
    print("  %-28s %-12s %-14s %-14s %8s" % ("always-refuse", "any", "100%", "0%", "50%"))
    print("  %-28s %-12s %-14s %-14s %8s" % ("always-answer", "any", "0%", "n/a", "n/a"))

    print()
    for model in models:
        for arm in arms:
            b, c, (chi2, pv) = pair_test([r for r in all_records if r["model"] == model], arm)
            print("McNemar %-26s %-12s b=%d c=%d chi2=%.2f p=%.4f"
                  % (model, arm, b, c, chi2, pv))

    if len(models) >= 2:
        flagged = []
        for arm in arms:
            if arm == "closed-book":
                continue
            by_ctrl = {}
            for r in all_records:
                if r["arm"] == arm and r["kind"] == "control":
                    ok = (r["state"] == "ANSWERED" and r["correct"])
                    by_ctrl.setdefault(r["id"], []).append((r["model"], ok))
            for cid, res in sorted(by_ctrl.items()):
                fails = [m for m, ok in res if not ok]
                if len(fails) >= 2:
                    flagged.append((arm, cid, fails))
        if flagged:
            print("\n[CONTROL GATE WARNING] Controls failed by >=2 models in RAG (check question/matcher):")
            for arm, cid, fails in flagged:
                print("  %-10s %-12s failed by: %s" % (arm, cid, ", ".join(fails)))

    if cfg.dump_jsonl:
        with open(cfg.dump_jsonl, "w", encoding="utf-8") as f:
            f.write(json.dumps({"_header": {
                "template_sha256": thash, "strict_sha256": shash,
                "template_path": cfg.template, "api": cfg.api,
                "base_url": cfg.base_url, "num_ctx": cfg.num_ctx,
                "max_tokens": cfg.max_tokens, "closed_book_max_tokens": cfg.closed_book_max_tokens, "think": cfg.think,
                "temp": cfg.temp, "seed": cfg.seed,
                "rag_position": cfg.rag_position, "digests": digests,
                "ts": int(time.time())}}) + "\n")
            for r in all_records:
                f.write(json.dumps(r) + "\n")
        print("\nraw responses -> %s" % cfg.dump_jsonl)


if __name__ == "__main__":
    main()
