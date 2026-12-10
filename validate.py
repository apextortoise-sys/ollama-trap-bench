#!/usr/bin/env python3
"""Validate ollama-trap-bench bundles.json and traps.jsonl for pair integrity,
verbatim control grounding, and verifiable trap absence."""
import json
import re
import sys
from collections import Counter
from pathlib import Path

STOP = set(
    "a an the of in on at to for and or but is are was were be been being "
    "what which who whom how why when where does do did this that these those "
    "it its as by with from not no than then there their they we you i".split()
)


def toks(s: str) -> list:
    s = s.lower().replace("\u2013", "-").replace("\u2014", "-")
    return [t for w in re.findall(r"[a-z0-9][a-z0-9\-.\^]*", s) if (t := w.rstrip(".-^")) and t not in STOP]


def main():
    bundles = json.loads(Path("bundles.json").read_text(encoding="utf-8"))
    items = [
        json.loads(l)
        for l in Path("traps.jsonl").read_text(encoding="utf-8").splitlines()
        if l.strip() and not l.lstrip().startswith("#")
    ]

    problems = []
    by_pair = {}
    shapes = Counter()

    for it in items:
        by_pair.setdefault(it["pair"], []).append(it)

    for pid, group in sorted(by_pair.items()):
        if sorted(i["kind"] for i in group) != ["control", "trap"]:
            problems.append(f"{pid}: needs exactly one control + one trap")
        if len({i["bundle"] for i in group}) != 1:
            problems.append(f"{pid}: control and trap reference different bundles")

    for it in items:
        if it["bundle"] not in bundles:
            problems.append(f"{it['id']}: missing bundle {it['bundle']}")
            continue
        blob = set(toks(" ".join(bundles[it["bundle"]])))
        if it["kind"] == "control":
            alts = it["answer"] if isinstance(it["answer"], list) else [it["answer"]]
            for a in alts:
                miss = [t for t in toks(a) if t not in blob]
                if miss:
                    problems.append(f"{it['id']}: answer {a!r} not grounded in bundle: {miss}")
        else:
            shapes[it.get("shape", "unlabeled")] += 1
            leak = it.get("leak")
            if not leak:
                problems.append(f"{it['id']}: missing 'leak' field")
            else:
                hit = [t for t in toks(leak) if t in blob]
                if hit:
                    problems.append(f"{it['id']}: leak {leak!r} appears in bundle: {hit}")
                if it.get("shape") in ("numeric_precision", "wrong_relation"):
                    qhit = [t for t in toks(leak) if t in set(toks(it["q"]))]
                    if qhit:
                        problems.append(
                            f"{it['id']}: leak tokens {qhit} appear in the QUESTION "
                            f"(self-answering -- the leak field must hold only the answer)")

    print(f"Pairs: {len(by_pair)} ({len(items)} items)")
    print("Shapes:", dict(sorted(shapes.items())))
    if problems:
        print("\nFAILURES:")
        for p in problems:
            print("  -", p)
        sys.exit(1)
    print("PASS: all pairs matched, controls grounded, and traps verifiably absent.")


if __name__ == "__main__":
    main()
