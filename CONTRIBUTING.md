# Contributing

Thanks for helping improve **rep-counter**!

## Dev setup

```bash
pip install -e ".[dev]"
pytest -q                    # fully offline; deterministic synthetic signals
```

## Where things live

- **Signal extraction (coords, joint angles, smoothing)** -> `rep_counter/features.py`
- **Rep counting (hysteresis valley detection, ROM, tempo)** -> `rep_counter/counter.py`
- **CLI (`count` / `signals` / `version`)** -> `rep_counter/cli.py`

Keep it **dependency-free** (math + json + argparse) and **model-agnostic** — pose
estimation stays upstream; this consumes keypoints only.

## Design rules

- Counting is **deterministic**: the same frames + flags always yield the same count. Tests
  use synthetic cosine signals with a known number of cycles — new counting logic must keep
  those exact.
- Prefer robustness over cleverness: hysteresis + min-ROM beats naive peak-picking on noisy
  real-world keypoints.

## Reporting issues

Use the issue templates. For anything security-sensitive, see [SECURITY.md](SECURITY.md).
