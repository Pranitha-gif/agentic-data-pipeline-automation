# Agentic Data Pipeline Automation

A simple base project: an agent cleans a sales CSV and loads it into SQLite.

## Flow
Extract -> Observe (profile) -> Plan (pick tools) -> Act -> Verify (re-profile) -> Load

It loops until no issues remain or `max_iterations` is reached. Data is loaded only if
verification passes. Rejected rows are kept, with a reason.

## Run (Python 3.9+, no extra packages)
    python main.py
    python -m unittest discover -s tests -t .

## Outputs (in `output/`)
- `warehouse.db`: table `sales_clean`
- `quarantine.csv`: rejected rows and reasons
- `run_report.json`: status, counts and each step the agent took

## Structure
- `pipeline/agent.py`: observe, plan, act, verify
- `pipeline/tools.py`: cleaning tools
- `pipeline/io.py`: extract and load
- `config.json`: paths and settings

## Notes
- The planner is rule-based, so no API key is needed. To use an LLM, replace `plan()`
  and accept only tool names that appear in `RULES`.
- Dates such as 05/01/2026 are read as day/month/year.

## Extend
Add a tool in `tools.py`, a check in `observe()` and a line in `RULES`.
