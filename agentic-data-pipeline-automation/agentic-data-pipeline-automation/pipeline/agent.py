"""Agent loop: observe -> plan -> act -> verify, repeated until the data is clean."""
import logging

from . import tools

log = logging.getLogger("agent")


def observe(rows):
    """Profile the data and count each kind of problem."""
    issues = {
        "untrimmed": sum(any(v != v.strip() for v in r.values()) for r in rows),
        "missing": sum(any(not r[c].strip() for c in tools.REQUIRED) for r in rows),
        "region": sum(r["region"] != (r["region"].strip().title() or "Unknown") for r in rows),
        "date": sum(bool(r["order_date"]) and tools.parse_date(r["order_date"]) != r["order_date"] for r in rows),
        "amount": sum(bool(r["amount"]) and str(tools.parse_amount(r["amount"])) != r["amount"] for r in rows),
        "duplicate": len(rows) - len({r["order_id"].strip() for r in rows}),
    }
    return {name: count for name, count in issues.items() if count}


# Planner rules: issue -> tool. List order is execution order.
RULES = [
    ("untrimmed", tools.trim_text),
    ("missing", tools.reject_missing),
    ("region", tools.standardize_region),
    ("date", tools.standardize_dates),
    ("amount", tools.standardize_amounts),
    ("duplicate", tools.remove_duplicates),
]


def plan(issues):
    return [tool for name, tool in RULES if name in issues]


def run(rows, max_iterations=3):
    quarantine, trace = [], []
    for iteration in range(1, max_iterations + 1):
        issues = observe(rows)
        if not issues:
            break
        steps = plan(issues)
        log.info("iteration %d | issues=%s | plan=%s", iteration, issues, [s.__name__ for s in steps])
        for step in steps:
            before = len(rows)
            try:
                rows, rejected = step(rows)
                status = "ok"
            except Exception as exc:  # keep going; verification decides the outcome
                log.error("%s failed: %s", step.__name__, exc)
                rejected, status = [], f"error: {exc}"
            quarantine += rejected
            trace.append({"iteration": iteration, "tool": step.__name__, "status": status,
                          "rows_in": before, "rows_out": len(rows)})
    return rows, quarantine, {"remaining_issues": observe(rows), "steps": trace}
