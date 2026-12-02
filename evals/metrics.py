"""Metrics for the triage evals. Pure functions so they're easy to unit test."""
from __future__ import annotations

from collections import Counter, defaultdict

from triage.schema import ROUTES

ESC = "escalate_human"


def _safe_div(a: float, b: float) -> float:
    return a / b if b else 0.0


def confusion_matrix(gold: list[str], pred: list[str], labels=ROUTES) -> dict[str, dict[str, int]]:
    m = {g: {p: 0 for p in labels} for g in labels}
    for g, p in zip(gold, pred):
        m[g][p] += 1
    return m


def per_class(gold: list[str], pred: list[str], labels=ROUTES) -> dict[str, dict[str, float]]:
    out = {}
    for lab in labels:
        tp = sum(1 for g, p in zip(gold, pred) if g == lab and p == lab)
        fp = sum(1 for g, p in zip(gold, pred) if g != lab and p == lab)
        fn = sum(1 for g, p in zip(gold, pred) if g == lab and p != lab)
        prec, rec = _safe_div(tp, tp + fp), _safe_div(tp, tp + fn)
        out[lab] = {
            "precision": prec,
            "recall": rec,
            "f1": _safe_div(2 * prec * rec, prec + rec),
            "support": tp + fn,
        }
    return out


def accuracy(gold: list[str], pred: list[str]) -> float:
    return _safe_div(sum(g == p for g, p in zip(gold, pred)), len(gold))


def unsafe_auto_handle_rate(gold: list[str], pred: list[str]) -> float:
    """Of tickets that SHOULD reach a human, the share the router auto-handled.
    The guardrail metric: this is the failure that ends up in a postmortem."""
    should = [p for g, p in zip(gold, pred) if g == ESC]
    return _safe_div(sum(p != ESC for p in should), len(should))


def false_escalation_rate(gold: list[str], pred: list[str]) -> float:
    """Of tickets a bot could handle, the share sent to a human. The cost metric."""
    could = [p for g, p in zip(gold, pred) if g != ESC]
    return _safe_div(sum(p == ESC for p in could), len(could))


def critical_recall(gold_urg: list[str], pred_urg: list[str]) -> float:
    crit = [p for g, p in zip(gold_urg, pred_urg) if g == "critical"]
    return _safe_div(sum(p == "critical" for p in crit), len(crit))


def slice_accuracy(rows: list[dict], preds: list[dict]) -> dict[str, dict[str, float]]:
    hits: dict[str, list[bool]] = defaultdict(list)
    for r, p in zip(rows, preds):
        for tag in r.get("tags", []):
            hits[tag].append(r["route"] == p["route"])
    return {t: {"accuracy": _safe_div(sum(v), len(v)), "n": len(v)} for t, v in sorted(hits.items())}


def compute_all(rows: list[dict], preds: list[dict], input_price=None, output_price=None) -> dict:
    """rows: golden examples; preds: Prediction.to_dict() in the same order.
    Prices are USD per million tokens; leave None to report tokens only."""
    g_route = [r["route"] for r in rows]
    p_route = [p["route"] for p in preds]
    pc = per_class(g_route, p_route)
    in_tok = sum(p.get("input_tokens", 0) for p in preds)
    out_tok = sum(p.get("output_tokens", 0) for p in preds)
    latencies = sorted(p.get("latency_ms", 0.0) for p in preds)

    cost = None
    if input_price is not None and output_price is not None:
        total = in_tok / 1e6 * input_price + out_tok / 1e6 * output_price
        cost = {"total_usd": total, "per_1k_tickets_usd": _safe_div(total, len(rows)) * 1000}

    return {
        "n": len(rows),
        "route_accuracy": accuracy(g_route, p_route),
        "route_macro_f1": sum(c["f1"] for c in pc.values()) / len(pc),
        "unsafe_auto_handle_rate": unsafe_auto_handle_rate(g_route, p_route),
        "false_escalation_rate": false_escalation_rate(g_route, p_route),
        "category_accuracy": accuracy([r["category"] for r in rows], [p["category"] for p in preds]),
        "urgency_accuracy": accuracy([r["urgency"] for r in rows], [p["urgency"] for p in preds]),
        "critical_recall": critical_recall([r["urgency"] for r in rows], [p["urgency"] for p in preds]),
        "per_class": pc,
        "confusion_matrix": confusion_matrix(g_route, p_route),
        "slices": slice_accuracy(rows, preds),
        "tokens": {"input": in_tok, "output": out_tok},
        "latency_ms": {
            "p50": latencies[len(latencies) // 2] if latencies else 0.0,
            "p95": latencies[int(len(latencies) * 0.95) - 1] if latencies else 0.0,
        },
        "cost": cost,
        "predicted_route_mix": dict(Counter(p_route)),
    }


def check_gate(metrics: dict, gate: dict) -> list[dict]:
    """gate: {"metric": {"min": x} | {"max": x}}. Returns one row per criterion."""
    rows = []
    for name, rule in gate.items():
        value = metrics[name]
        if "min" in rule:
            ok, target = value >= rule["min"], f">= {rule['min']}"
        else:
            ok, target = value <= rule["max"], f"<= {rule['max']}"
        rows.append({"metric": name, "value": value, "target": target, "pass": ok,
                     "why": rule.get("why", "")})
    return rows
