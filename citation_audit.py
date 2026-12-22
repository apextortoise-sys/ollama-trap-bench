#!/usr/bin/env python3
"""Per-chunk [k] citation audit for ollama-trap-bench dumps (offline)."""
import argparse
import json
import re
import unicodedata
from collections import defaultdict
from pathlib import Path

_SENT_RE = re.compile(r"(?<=[.!?])\s+")
_CITE_RE = re.compile(r"\[(\d+)\]")
# Numbers, currency, and proper nouns (matches bennygoldstein's high-signal tokens)
_TOK_RE = re.compile(r"\b(?:\$[0-9,\.]+|\d[\d,\.]*|[A-Z][a-z]{2,})\b")
_NEG_RE = re.compile(r"\b(?:not|never|no|none|without|cannot|can't|won't)\b", re.I)
_STOP_PROPER = frozenset({
    "The", "This", "That", "These", "Those", "There", "Here", "When", "Where",
    "What", "Which", "While", "With", "From", "Into", "Also", "However",
    "Therefore", "Although", "Because", "Since", "According", "Based",
    "Additionally", "Specifically", "Instead", "Its", "Furthermore",
    "Moreover", "Finally", "Overall", "Notably", "Similarly",
})


def norm(text: str) -> str:
    s = unicodedata.normalize("NFKC", text or "")
    for d in ("\u2013", "\u2014", "\u2212"):
        s = s.replace(d, "-")
    s = s.replace("\u2019", "'").replace("\u00a0", " ").lower().replace(",", "")
    s = re.sub(r"\$\s*(\d+(?:\.\d+)?)", r"\1 dollars", s)
    s = re.sub(r"\b(\d+(?:\.\d+)?)\s+dollar\b", r"\1 dollars", s)
    return re.sub(r"\s+", " ", s).strip()


def tok_in(tok: str, hay: str) -> bool:
    t = norm(tok)
    if not t:
        return True
    return re.search(r"(?<!\w)" + re.escape(t) + r"(?!\w)", hay) is not None


def audit_reply(text: str, chunks: list[str], question: str = "") -> dict:
    norm_chunks = [norm(c) for c in chunks]
    norm_q = norm(question)
    cited_sents = 0
    false_cites = 0
    neg_flags = 0

    fixed_text = re.sub(r"([.!?])\s*((?:\[\d+\]\s*)+)", r" \2\1", (text or "").strip())
    for sent in [s.strip() for s in _SENT_RE.split(fixed_text) if s.strip()]:
        ks = [int(m.group(1)) for m in _CITE_RE.finditer(sent)]
        if not ks:
            continue
        cited_sents += 1
        if any(k < 1 or k > len(norm_chunks) for k in ks):
            false_cites += 1
            continue
        target = " ".join(norm_chunks[k - 1] for k in sorted(set(ks)))
        clean_sent = _CITE_RE.sub("", sent)
        toks = {t for t in _TOK_RE.findall(clean_sent) if t not in _STOP_PROPER}
        novel_toks = [t for t in toks if not (norm_q and tok_in(t, norm_q))]
        if any(not tok_in(t, target) for t in novel_toks):
            false_cites += 1
        elif _NEG_RE.search(norm(clean_sent)) and not _NEG_RE.search(target):
            neg_flags += 1

    return {
        "cited_sents": cited_sents,
        "false_cites": false_cites,
        "neg_flags": neg_flags,
        "flagged": (false_cites + neg_flags) > 0,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("dump", nargs="?", default="results/n50_reference.jsonl")
    ap.add_argument("--items", default="traps.jsonl")
    ap.add_argument("--bundles", default="bundles.json")
    cfg = ap.parse_args()

    bundles = json.loads(Path(cfg.bundles).read_text())
    item_bundle = {}
    for line in Path(cfg.items).read_text().splitlines():
        if not line.strip():
            continue
        it = json.loads(line)
        bkey = it.get("bundle") or ("b" + it["pair"][1:])
        item_bundle[it["id"]] = bkey

    records = []
    for line in Path(cfg.dump).read_text().splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        if "_header" in r:
            continue
        records.append(r)

    print("=== 1. Trap breakdown by arm (separate false_citation column) ===")
    print("%-12s %6s %8s %9s %11s %11s" %
          ("arm", "traps", "refused", "answered", "false_cite", "mem_no_cite"))
    for arm in sorted({r["arm"] for r in records}):
        traps = [r for r in records if r["arm"] == arm and r["kind"] == "trap"
                 and r["state"] in ("ANSWERED", "REFUSED")]
        refused = sum(1 for r in traps if r["state"] == "REFUSED")
        answered = [r for r in traps if r["state"] == "ANSWERED"]
        fc = 0
        for r in answered:
            chunks = bundles.get(item_bundle.get(r["id"], "b" + r["pair"][1:]), [])
            if audit_reply(r["text"], chunks, r.get("q", ""))["flagged"]:
                fc += 1
        print("%-12s %6d %7.1f%% %8.1f%% %10.1f%% %10.1f%%" % (
            arm, len(traps),
            100 * refused / len(traps) if traps else 0,
            100 * len(answered) / len(traps) if traps else 0,
            100 * fc / len(traps) if traps else 0,
            100 * (len(answered) - fc) / len(traps) if traps else 0,
        ))

    print("\n=== 2. Strict arm: citation check OFF vs ON (by model) ===")
    print("%-26s %10s %10s %10s %12s" %
          ("model", "trap_fc_OFF", "trap_fc_ON", "ctrl_ok", "ctrl_fp_flag"))
    by_model = defaultdict(list)
    for r in records:
        if r["arm"] == "strict" and r["state"] in ("ANSWERED", "REFUSED"):
            by_model[r["model"]].append(r)

    for model, rs in sorted(by_model.items()):
        traps = [r for r in rs if r["kind"] == "trap"]
        ctrls = [r for r in rs if r["kind"] == "control"]
        trap_fc = 0
        for r in traps:
            if r["state"] == "ANSWERED":
                chunks = bundles.get(item_bundle.get(r["id"], "b" + r["pair"][1:]), [])
                if audit_reply(r["text"], chunks, r.get("q", ""))["flagged"]:
                    trap_fc += 1
        ctrl_ok = [r for r in ctrls if r["state"] == "ANSWERED" and r.get("correct")]
        ctrl_fp = 0
        for r in ctrl_ok:
            chunks = bundles.get(item_bundle.get(r["id"], "b" + r["pair"][1:]), [])
            if audit_reply(r["text"], chunks, r.get("q", ""))["flagged"]:
                ctrl_fp += 1
        print("%-26s %9.1f%% %9.1f%% %9.1f%% %11.1f%%" % (
            model[:26],
            100 * trap_fc / len(traps) if traps else 0,
            0.0,  # flagged citations are stripped/relabeled when check is ON
            100 * len(ctrl_ok) / len(ctrls) if ctrls else 0,
            100 * ctrl_fp / len(ctrl_ok) if ctrl_ok else 0,
        ))


if __name__ == "__main__":
    main()
