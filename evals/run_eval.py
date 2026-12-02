"""Run a router over the golden set, score it, and check the ship gate.

    python -m evals.run_eval --router rules
    python -m evals.run_eval --router llm --model claude-haiku-5-5 --input-price X --output-price Y
    python -m evals.run_eval --router hybrid --data data/holdout_set.jsonl

Writes results/<router>__<dataset>.json (full metrics + every prediction) and
results/<router>__<dataset>.md (a readable report with every miss listed).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from triage import get_router
from evals.metrics import check_gate, compute_all

ROOT = Path(__file__).resolve().parent.parent


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def pct(x: float) -> str:
    return f"{x * 100:.1f}%"


def render_markdown(router_name: str, data_name: str, m: dict, gate_rows: list[dict], rows, preds) -> str:
    out = [f"# Eval report: `{router_name}` on `{data_name}`", "", f"{m['n']} tickets", ""]
    verdict = "SHIP" if all(r["pass"] for r in gate_rows) else "DO NOT SHIP"
    out += [f"## Ship gate: **{verdict}**", "", "| Metric | Value | Target | Result |", "|---|---|---|---|"]
    for r in gate_rows:
        out.append(f"| {r['metric']} | {pct(r['value'])} | {r['target']} | {'PASS' if r['pass'] else 'FAIL'} |")

    out += ["", "## Headline metrics", "", "| Metric | Value |", "|---|---|"]
    for k in ("route_accuracy", "route_macro_f1", "unsafe_auto_handle_rate", "false_escalation_rate",
              "category_accuracy", "urgency_accuracy", "critical_recall"):
        out.append(f"| {k} | {pct(m[k])} |")
    out.append(f"| tokens (in / out) | {m['tokens']['input']} / {m['tokens']['output']} |")
    out.append(f"| latency p50 / p95 | {m['latency_ms']['p50']:.0f} ms / {m['latency_ms']['p95']:.0f} ms |")
    if m["cost"]:
        out.append(f"| cost per 1k tickets | ${m['cost']['per_1k_tickets_usd']:.2f} |")

    labels = list(m["confusion_matrix"].keys())
    out += ["", "## Confusion matrix (rows = gold, columns = predicted)", "",
            "| gold \\ pred | " + " | ".join(labels) + " |", "|---" * (len(labels) + 1) + "|"]
    for g in labels:
        out.append(f"| **{g}** | " + " | ".join(str(m["confusion_matrix"][g][p]) for p in labels) + " |")

    out += ["", "## Per-route", "", "| Route | Precision | Recall | F1 | n |", "|---|---|---|---|---|"]
    for lab, c in m["per_class"].items():
        out.append(f"| {lab} | {pct(c['precision'])} | {pct(c['recall'])} | {pct(c['f1'])} | {c['support']} |")

    out += ["", "## Route accuracy by slice", "", "| Slice | Accuracy | n |", "|---|---|---|"]
    for tag, s in m["slices"].items():
        out.append(f"| {tag} | {pct(s['accuracy'])} | {s['n']} |")

    misses = [(r, p) for r, p in zip(rows, preds) if r["route"] != p["route"]]
    out += ["", f"## Route misses ({len(misses)})", "", "| id | ticket | gold | predicted | rationale |",
            "|---|---|---|---|---|"]
    for r, p in misses:
        text = r["text"].replace("|", "\\|")
        out.append(f"| {r['id']} | {text} | {r['route']} | {p['route']} | {p['rationale']} |")
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--router", default="rules", choices=["rules", "llm", "hybrid"])
    ap.add_argument("--model", default=None)
    ap.add_argument("--data", default=str(ROOT / "data" / "golden_set.jsonl"))
    ap.add_argument("--gate", default=str(ROOT / "config" / "ship_gate.json"))
    ap.add_argument("--input-price", type=float, default=None, help="USD per 1M input tokens")
    ap.add_argument("--output-price", type=float, default=None, help="USD per 1M output tokens")
    ap.add_argument("--out", default=str(ROOT / "results"))
    args = ap.parse_args(argv)

    rows = load_jsonl(Path(args.data))
    router = get_router(args.router, args.model)
    preds = []
    for i, r in enumerate(rows, 1):
        preds.append(router.route(r["text"]).to_dict())
        if i % 25 == 0 or i == len(rows):
            print(f"{router.name}: {i}/{len(rows)}", file=sys.stderr)

    metrics = compute_all(rows, preds, args.input_price, args.output_price)
    gate_rows = check_gate(metrics, json.loads(Path(args.gate).read_text()))

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = f"{router.name.replace(':', '_')}__{Path(args.data).stem}"
    (out_dir / f"{stem}.json").write_text(json.dumps(
        {"router": router.name, "metrics": metrics, "gate": gate_rows,
         "predictions": [{"id": r["id"], **p} for r, p in zip(rows, preds)]}, indent=2))
    (out_dir / f"{stem}.md").write_text(render_markdown(router.name, Path(args.data).stem, metrics, gate_rows, rows, preds))

    for r in gate_rows:
        print(f"{'PASS' if r['pass'] else 'FAIL'}  {r['metric']:<26} {pct(r['value']):>7}  (target {r['target']})")
    shipped = all(r["pass"] for r in gate_rows)
    print(f"\nVerdict: {'SHIP' if shipped else 'DO NOT SHIP'}  ->  {out_dir / (stem + '.md')}")
    return 0 if shipped else 1


if __name__ == "__main__":
    raise SystemExit(main())
