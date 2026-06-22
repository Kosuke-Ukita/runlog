# Project notes for agents

- Python 3.10+, standard library only (no new runtime dependencies without
  a strong reason — this project is meant to stay install-free).
- Run `pytest` before considering any change done. All tests in `tests/`
  must pass; do not edit or delete a test to make it pass.
- `step` is currently stored as `TEXT` in SQLite. If you change it to
  `INTEGER`, update the schema, any existing migration path, and confirm
  `ORDER BY step` still works as expected.
- CLI commands live in `runlog/cli.py`; storage logic lives in
  `runlog/db.py`. Keep that split — `cli.py` should not contain SQL, and
  `db.py` should not print or read `sys.argv`.
- Prefer small, focused diffs. One issue, one fix.
