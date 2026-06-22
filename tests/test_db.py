import csv
import io

import pytest

from runlog import db


@pytest.fixture
def conn(tmp_path):
    return db.connect(tmp_path / "runs.db")


def test_log_and_list_run(conn):
    db.log_metric(conn, "run1", 1, "loss", 0.5)
    runs = db.list_runs(conn)
    assert [r[0] for r in runs] == ["run1"]


def test_steps_are_ordered_numerically(conn):
    """Issue #3: steps must sort numerically (1, 2, 10), not lexicographically."""
    for step in [1, 2, 10]:
        db.log_metric(conn, "run1", step, "loss", float(step))
    metrics = db.get_metrics(conn, "run1")
    steps = [int(m.step) for m in metrics]
    assert steps == [1, 2, 10], f"expected numeric order, got {steps}"


def test_export_csv_escapes_commas_in_values(conn):
    """Issue #1: a note containing a comma must not corrupt the CSV column count."""
    db.log_metric(conn, "run1", 1, "note", "loss spike, restarted from checkpoint")
    csv_text = db.export_csv(conn, "run1")
    reader = list(csv.reader(io.StringIO(csv_text)))
    header, row = reader[0], reader[1]
    assert len(row) == len(header), f"row split into {len(row)} fields, expected {len(header)}"
