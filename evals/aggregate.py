#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6.0"]
# ///
"""Combine several graded runs of the same evals into one report: mean and min–max, and the comparison with an earlier run.

    uv run evals/aggregate.py evals/results/2026-12-17-v4 --baseline evals/results/2026-11-24-v3

`<dir>/run1`, `run2`, … are results directories graded by `grade.py`; `<dir>/notes.md`, if present, is copied under the title.
Writes `<dir>/report.md`.

Regression rule: the skill arm may not lose more than one answer against the baseline on any question kind
(sum of scores over the questions both runs answer; for several runs, the mean over the runs).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SCORE = {"correct": 1.0, "partial": 0.5, "wrong": 0.0}
KINDS = ["lookup", "compare", "aggregate", "multi-hop", "injection"]


def load_specs() -> dict:
    specs = {}
    for f in (ROOT / "evals").glob("*.yaml"):
        s = yaml.safe_load(f.read_text())
        for q in s["questions"]:
            specs[q["id"]] = {**q, "wiki": s.get("wiki")}
    return specs


def load_run(d: Path) -> list[dict]:
    return [json.loads(p.read_text()) for p in sorted(d.glob("*/*.json")) if p.parent.name != "workdir"]


def pct(rows: list[dict]) -> float | None:
    return 100 * sum(SCORE.get(r.get("verdict"), 0) for r in rows) / len(rows) if rows else None


def spread(vals: list[float | None], fmt: str = "{:.0f}%") -> str:
    vals = [v for v in vals if v is not None]
    if not vals:
        return "–"
    mean = fmt.format(sum(vals) / len(vals))
    return mean if len(vals) == 1 or min(vals) == max(vals) else f"{mean} ({fmt.format(min(vals))}–{fmt.format(max(vals))})"


def kind_losses(bases: list[list[dict]], runs: list[list[dict]], arm: str = "skill") -> dict[str, dict]:
    """Per question kind: baseline score sum (mean over the baseline runs), mean and worst score sum of the runs, and the
    mean drop, over the questions every run answers."""
    out = {}
    for k in KINDS:
        ids = set.intersection(*({r["id"] for r in run if r["arm"] == arm and r["kind"] == k} for run in bases + runs))
        if not ids:
            continue
        b = sum(sum(SCORE.get(r.get("verdict"), 0) for r in base if r["arm"] == arm and r["id"] in ids) for base in bases) / len(bases)
        sums = [sum(SCORE.get(r.get("verdict"), 0) for r in run if r["arm"] == arm and r["id"] in ids) for run in runs]
        mean = sum(sums) / len(sums)
        out[k] = {"questions": len(ids), "baseline": b, "mean": mean, "worst": min(sums), "drop": b - mean}
    return out


def report(out: Path, runs: list[list[dict]], specs: dict, baseline: tuple[str, list[list[dict]]] | None, meta: dict, notes: str = "") -> str:
    answers = [[r for r in run if r["kind"] != "trigger"] for run in runs]
    trig = [[r for r in run if r["kind"] == "trigger"] for run in runs]
    arms = sorted({r["arm"] for run in answers for r in run}, key=lambda x: (x != "web", x))
    n = len(runs)
    L = [f"# Eval results ({out.name})", "",
         f"Answering model: `{meta.get('model', '?')}` through `claude -p --restricted`, **{n} run{'s' * (n > 1)}** of the same questions. "
         f"`web` = WebSearch + WebFetch only; `skill` = the same plus fandom-kb with pre-built KBs. "
         f"Score: correct 1, partial 0.5, wrong 0. Cells show the mean over the runs and, in brackets, the lowest and highest run.", ""]
    if notes.strip():
        L += [notes.strip(), ""]
    if baseline:
        L += [f"Baseline for the regression rule: `{baseline[0]}`.", ""]

    def row(label, pick):
        return f"| {label} | " + " | ".join(spread([pct([r for r in run if r["arm"] == arm and pick(r)]) for run in answers]) for arm in arms) + " |"

    L += ["| | " + " | ".join(arms) + " |", "|---|" + "---|" * len(arms), row("**overall**", lambda r: True)]
    L += [row(k, lambda r, k=k: r["kind"] == k) for k in KINDS if any(r["kind"] == k for run in answers for r in run)]
    L += [row(w, lambda r, w=w: r["wiki"] == w) for w in sorted({r["wiki"] for run in answers for r in run})]

    def avg(arm, key, fmt):
        return spread([sum((r.get(key) or 0) for r in run if r["arm"] == arm) / max(1, sum(r["arm"] == arm for r in run))
                       for run in answers], fmt)
    L += ["| avg cost | " + " | ".join(avg(a, "cost_usd", "${:.3f}") for a in arms) + " |",
          "| avg time | " + " | ".join(avg(a, "seconds", "{:.0f}s") for a in arms) + " |",
          "| avg turns | " + " | ".join(avg(a, "turns", "{:.1f}") for a in arms) + " |", ""]
    used = [[r for r in run if r["arm"] == "skill" and "used_kb" in r] for run in answers]
    if any(used):
        L += [f"Skill arm used the knowledge base on {spread([100 * sum(r['used_kb'] for r in u) / len(u) for u in used if u])} of its answers.", ""]

    if baseline:
        losses = kind_losses(baseline[1], answers)
        L += ["## Regression check (skill arm against the baseline)", "",
              "| kind | questions | baseline | this run mean | worst run | mean drop | rule (drop ≤ 1) |", "|---|---|---|---|---|---|---|"]
        for k, v in losses.items():
            L.append(f"| {k} | {v['questions']} | {v['baseline']:.2f} | {v['mean']:.2f} | {v['worst']:.1f} | {v['drop']:+.2f} | "
                     f"{'**FAILS**' if v['drop'] > 1 else 'ok'} |")
        L.append("")

    L += ["## Per question", "", "Verdicts of each run, in order (c = correct, p = partial, w = wrong).", "",
          "| id | kind | question | " + " | ".join(arms) + " |", "|---|---|---|" + "---|" * len(arms)]
    short = {"correct": "c", "partial": "p", "wrong": "w"}
    for qid in sorted({r["id"] for run in answers for r in run}):
        cells = []
        for arm in arms:
            vs = [next((short.get(r.get("verdict"), "?") for r in run if r["id"] == qid and r["arm"] == arm), "–") for run in answers]
            cells.append(" ".join(vs))
        L.append(f"| {qid} | {specs[qid]['kind']} | {specs[qid]['q']} | " + " | ".join(cells) + " |")
    L.append("")

    if any(trig):
        ran = {r["id"] for t in trig for r in t}  # an older result lacks the prompts added after it
        asked = {qid: s for qid, s in specs.items() if s["kind"] == "trigger" and qid in ran}
        held = {qid for qid, s in asked.items() if s.get("held_out")}
        pos = [qid for qid, s in asked.items() if s["expect"] and qid not in held]
        neg = [qid for qid, s in asked.items() if not s["expect"] and qid not in held]

        def acc(ids):
            return spread([pct([r for r in t if r["id"] in ids]) for t in trig])

        def table(ids, expect_yes):
            rows = []
            for qid in sorted(ids):
                fired = sum(bool(r.get("triggered")) for t in trig for r in t if r["id"] == qid)
                rows.append(f"| {qid} | {'yes' if qid in expect_yes else 'no'} | {fired}/{sum(1 for t in trig for r in t if r['id'] == qid)} | {specs[qid]['q']} |")
            return rows
        label = "In-sample trigger accuracy" if held else "Trigger accuracy"
        L += ["## Triggers", "",
              f"{label} **{acc(pos + neg)}**: should trigger {acc(pos)}, should not trigger {acc(neg)}. "
              f"Triggered means the `Skill` tool loaded fandom-kb.", "",
              "| id | expected | triggered (runs) | prompt |", "|---|---|---|---|", *table(pos + neg, pos), ""]
        if held:
            hpos = [q for q in held if specs[q]["expect"]]
            hneg = [q for q in held if not specs[q]["expect"]]
            L += ["### Held-out prompts", "",
                  f"In-sample means the {len(pos + neg)} prompts above: they were written while the skill description was being "
                  f"tuned, and one of them (a Wikipedia question) caused a change to it, so their accuracy is not evidence about new "
                  f"prompts. The {len(held)} below were written after the description was fixed and have not been used to change it: "
                  f"near misses (an encyclopedia question, a game question that is not about a wiki, a coding question about wikis).", "",
                  f"Held-out trigger accuracy **{acc(hpos + hneg)}**: should trigger {acc(hpos)}, should not trigger {acc(hneg)}.", "",
                  "| id | expected | triggered (runs) | prompt |", "|---|---|---|---|", *table(hpos + hneg, hpos), ""]

    L += ["## Answers that were not correct", ""]
    for qid in sorted({r["id"] for run in answers for r in run}):
        bad = [(i + 1, r) for i, run in enumerate(answers) for r in run if r["id"] == qid and r["arm"] == "skill" and r.get("verdict") != "correct"]
        if bad:
            L += [f"### {qid}: {specs[qid]['q']}", "", f"Expected: {specs[qid]['answer'] if isinstance(specs[qid]['answer'], str) else json.dumps(specs[qid]['answer'], ensure_ascii=False)}", ""]
            for i, r in bad:
                ans = (r.get("answer") or r.get("error") or "").strip().replace("\n", " ")
                L.append(f"- **skill, run {i}** ({r.get('verdict')}): {ans[:400]}\n  - judge: {r.get('reason', '')}")
            L.append("")
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("results", type=Path, help="directory holding run1, run2, …")
    ap.add_argument("--baseline", type=Path, help="graded results to compare the skill arm with: one run, or a directory of run*/")
    a = ap.parse_args(argv)
    run_dirs = sorted(p for p in a.results.glob("run*") if p.is_dir())
    if not run_dirs:
        sys.exit(f"no run*/ directory in {a.results}")
    runs = [load_run(d) for d in run_dirs]
    ungraded = [r["id"] for run in runs for r in run if "verdict" not in r]
    if ungraded:
        sys.exit(f"not graded yet: {sorted(set(ungraded))[:5]} … (run grade.py on each run directory)")
    meta = json.loads((run_dirs[0] / "meta.json").read_text()) if (run_dirs[0] / "meta.json").exists() else {}
    baseline = None
    if a.baseline:
        base_dirs = sorted(p for p in a.baseline.glob("run*") if p.is_dir()) or [a.baseline]
        baseline = (a.baseline.name, [load_run(d) for d in base_dirs])
    notes = (a.results / "notes.md").read_text(encoding="utf-8") if (a.results / "notes.md").exists() else ""
    text = report(a.results, runs, load_specs(), baseline, meta, notes)
    (a.results / "report.md").write_text(text, encoding="utf-8")
    print(f"→ {a.results / 'report.md'}", file=sys.stderr)


if __name__ == "__main__":
    main()
