import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def run_cli(tmp_path, *args):
    db_path = tmp_path / "runs.db"
    cmd = [sys.executable, "-m", "runlog.cli", "--db", str(db_path), *args]
    return subprocess.run(cmd, capture_output=True, text=True, cwd=REPO_ROOT)


def test_log_then_list(tmp_path):
    run_cli(tmp_path, "log", "--run", "r1", "--step", "1", "--key", "loss", "--value", "0.5")
    result = run_cli(tmp_path, "list")
    assert "r1" in result.stdout


def test_compare_handles_metric_missing_from_one_run(tmp_path):
    """Issue #2: comparing must not crash when a metric exists in only one run."""
    run_cli(tmp_path, "log", "--run", "r1", "--step", "1", "--key", "f1", "--value", "0.9")
    run_cli(tmp_path, "log", "--run", "r2", "--step", "1", "--key", "loss", "--value", "0.4")
    result = run_cli(tmp_path, "compare", "r1", "r2")
    assert result.returncode == 0, result.stderr
    assert "f1" in result.stdout


def test_list_supports_since_filter(tmp_path):
    """Issue #4: `list --since` should filter runs by creation date."""
    run_cli(tmp_path, "log", "--run", "r1", "--step", "1", "--key", "loss", "--value", "0.5")
    result = run_cli(tmp_path, "list", "--since", "2099-01-01")
    assert result.returncode == 0, result.stderr
    assert "r1" not in result.stdout


def test_export_json_format_is_supported(tmp_path):
    """Issue #5: --format json should work, not just csv."""
    run_cli(tmp_path, "log", "--run", "r1", "--step", "1", "--key", "loss", "--value", "0.5")
    result = run_cli(tmp_path, "export", "--run", "r1", "--format", "json")
    assert result.returncode == 0, result.stderr
    data = json.loads(result.stdout)
    assert data[0]["key"] == "loss"
