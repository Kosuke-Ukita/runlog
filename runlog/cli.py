"""Command-line interface for runlog."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import db


def cmd_init(args: argparse.Namespace) -> int:
    db.init_db(Path(args.db))
    print(f"Initialized runlog database at {args.db}")
    return 0


def cmd_log(args: argparse.Namespace) -> int:
    conn = db.connect(Path(args.db))
    db.log_metric(conn, args.run, args.step, args.key, args.value)
    if args.note:
        db.log_metric(conn, args.run, args.step, "note", args.note)
    print(f"Logged {args.key}={args.value} at step {args.step} for run {args.run}")
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    conn = db.connect(Path(args.db))
    for run_id, created_at in db.list_runs(conn):
        print(f"{run_id}\t{created_at}")
    return 0


def cmd_export(args: argparse.Namespace) -> int:
    conn = db.connect(Path(args.db))
    if args.format == "csv":
        sys.stdout.write(db.export_csv(conn, args.run))
        return 0
    print(f"Unsupported format: {args.format}", file=sys.stderr)
    return 1


def cmd_compare(args: argparse.Namespace) -> int:
    conn = db.connect(Path(args.db))
    result = db.compare_runs(conn, args.run_a, args.run_b)
    for key, (val_a, val_b) in sorted(result.items()):
        # BUG: assumes both runs always logged this metric. Crashes with
        # TypeError when one side is None. See issue #2.
        delta = float(val_a) - float(val_b)
        print(f"{key}: {args.run_a}={val_a} {args.run_b}={val_b} delta={delta:+.4f}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="runlog", description="A tiny local-first experiment tracker.")
    parser.add_argument("--db", default=str(db.DEFAULT_DB_PATH), help="Path to the SQLite database")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Initialize a new runlog database")
    p_init.set_defaults(func=cmd_init)

    p_log = sub.add_parser("log", help="Log a metric value")
    p_log.add_argument("--run", required=True)
    p_log.add_argument("--step", type=int, required=True)
    p_log.add_argument("--key", required=True)
    p_log.add_argument("--value", type=float, required=True)
    p_log.add_argument("--note", default=None, help="Optional free-text note attached at this step")
    p_log.set_defaults(func=cmd_log)

    p_list = sub.add_parser("list", help="List all runs")
    # TODO (issue #4): support --since to filter by creation date.
    p_list.set_defaults(func=cmd_list)

    p_export = sub.add_parser("export", help="Export a run's metrics")
    p_export.add_argument("--run", required=True)
    # TODO (issue #5): support --format json in addition to csv.
    p_export.add_argument("--format", default="csv", choices=["csv"])
    p_export.set_defaults(func=cmd_export)

    p_compare = sub.add_parser("compare", help="Compare two runs")
    p_compare.add_argument("run_a")
    p_compare.add_argument("run_b")
    p_compare.set_defaults(func=cmd_compare)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
