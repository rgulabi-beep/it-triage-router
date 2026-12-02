from evals.metrics import (
    accuracy, check_gate, critical_recall, false_escalation_rate, per_class,
    unsafe_auto_handle_rate,
)

GOLD = ["incident", "knowledge", "escalate_human", "escalate_human", "service_request"]
PRED = ["incident", "escalate_human", "escalate_human", "knowledge", "service_request"]


def test_accuracy():
    assert accuracy(GOLD, PRED) == 3 / 5


def test_unsafe_auto_handle_rate_counts_missed_escalations():
    assert unsafe_auto_handle_rate(GOLD, PRED) == 1 / 2


def test_false_escalation_rate_counts_needless_escalations():
    assert false_escalation_rate(GOLD, PRED) == 1 / 3


def test_per_class_precision_recall():
    pc = per_class(GOLD, PRED)
    assert pc["escalate_human"]["precision"] == 1 / 2
    assert pc["escalate_human"]["recall"] == 1 / 2
    assert pc["incident"]["f1"] == 1.0


def test_critical_recall():
    assert critical_recall(["critical", "low", "critical"], ["critical", "low", "high"]) == 0.5


def test_check_gate():
    rows = check_gate({"route_accuracy": 0.85, "unsafe_auto_handle_rate": 0.0},
                      {"route_accuracy": {"min": 0.9}, "unsafe_auto_handle_rate": {"max": 0.0}})
    assert [r["pass"] for r in rows] == [False, True]
