"""Tools the agent can choose from. Each takes rows and returns (rows, rejected)."""
import math
from datetime import datetime

COLUMNS = ["order_id", "order_date", "customer", "region", "amount"]
REQUIRED = ["order_id", "order_date", "customer", "amount"]
# Slash and dash dates are read as day-first (DD/MM/YYYY).
DATE_FORMATS = ["%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"]


def parse_date(text):
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt).strftime("%Y-%m-%d")
        except ValueError:
            pass
    return None


def parse_amount(text):
    try:
        value = float(text.replace(",", ""))
    except ValueError:
        return None
    return value if math.isfinite(value) and value > 0 else None


def trim_text(rows):
    return [{k: v.strip() for k, v in r.items()} for r in rows], []


def standardize_region(rows):
    return [{**r, "region": r["region"].title() or "Unknown"} for r in rows], []


def _convert(rows, column, parser, reason):
    good, bad = [], []
    for r in rows:
        value = parser(r[column])
        if value is None:
            bad.append({**r, "reason": reason})
        else:
            good.append({**r, column: str(value)})
    return good, bad


def standardize_dates(rows):
    return _convert(rows, "order_date", parse_date, "invalid date")


def standardize_amounts(rows):
    return _convert(rows, "amount", parse_amount, "invalid amount")


def reject_missing(rows):
    good, bad = [], []
    for r in rows:
        missing = [c for c in REQUIRED if not r[c]]
        if missing:
            bad.append({**r, "reason": "missing " + ", ".join(missing)})
        else:
            good.append(r)
    return good, bad


def remove_duplicates(rows):
    seen, good, bad = {}, [], []
    for r in rows:
        key = r["order_id"]
        if key not in seen:
            seen[key] = r
            good.append(r)
        else:
            reason = "exact duplicate" if seen[key] == r else "conflicting order_id"
            bad.append({**r, "reason": reason})
    return good, bad
