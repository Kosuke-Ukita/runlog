# runlog

A tiny, local-first experiment tracker for ML/DL training runs. No server,
no account, no dashboard — just a SQLite file next to your code.

```bash
pip install -e ".[dev]"

runlog init
runlog log --run baseline --step 1 --key loss --value 0.83
runlog log --run baseline --step 2 --key loss --value 0.61
runlog list
runlog export --run baseline --format csv
runlog compare baseline experiment-a
```

## Commands

| Command | What it does |
|---|---|
| `runlog init` | Create a new SQLite database in `.runlog/runs.db` |
| `runlog log` | Log a metric value for a run at a given step |
| `runlog list` | List all known runs |
| `runlog export` | Export a run's metrics (currently CSV only) |
| `runlog compare` | Compare the latest value of every metric between two runs |

## Development

```bash
pip install -e ".[dev]"
pytest
```

## Status

Early, rough around the edges — see open issues for known bugs and
planned features.
