import json
import logging
import sys
from pathlib import Path

from pipeline import agent, io

ROOT = Path(__file__).resolve().parent


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    cfg = json.loads((ROOT / "config.json").read_text())
    source = io.extract(ROOT / cfg["input_csv"])
    clean, quarantine, result = agent.run(source, cfg["max_iterations"])
    io.write_quarantine(quarantine, ROOT / cfg["quarantine_csv"])

    success = not result["remaining_issues"]
    if success:  # quality gate: never load data that failed verification
        io.load(clean, ROOT / cfg["database"], cfg["table"])

    report = {"status": "success" if success else "failed", "rows_read": len(source),
              "rows_clean": len(clean), "rows_quarantined": len(quarantine), **result}
    (ROOT / cfg["report"]).write_text(json.dumps(report, indent=2))
    print({k: report[k] for k in ("status", "rows_read", "rows_clean", "rows_quarantined")})
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
