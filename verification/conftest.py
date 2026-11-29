"""Records which requirement each test verifies, and whether it passed.

Writes reports/test_results.json at the end of every pytest run.
tools/trace_report.py reads that file to build the traceability matrix.
"""

import json
from pathlib import Path

RESULTS = Path(__file__).resolve().parent.parent / "reports" / "test_results.json"
_requirements = {}   # test id -> requirement IDs from @pytest.mark.req
_outcomes = {}       # test id -> "passed" / "failed" / "skipped"


def pytest_collection_modifyitems(items):
    for item in items:
        _requirements[item.nodeid] = [m.args[0] for m in item.iter_markers("req")]


def pytest_runtest_logreport(report):
    if report.when == "call" or report.outcome != "passed":
        _outcomes[report.nodeid] = report.outcome


def pytest_sessionfinish(session):
    RESULTS.parent.mkdir(exist_ok=True)
    results = [{"test": nodeid, "requirements": reqs, "outcome": _outcomes.get(nodeid, "not run")}
               for nodeid, reqs in _requirements.items()]
    RESULTS.write_text(json.dumps(results, indent=2), encoding="utf-8")