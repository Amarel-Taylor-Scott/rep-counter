# rep-counter

Count calisthenics **reps** — with tempo and range-of-motion — from a stream of pose
keypoints. Your phone's pose model does the seeing; this does the counting, with plain,
deterministic signal processing. Pure standard library, no dependencies, model-agnostic.

```bash
$ rep-counter count pushups.json --signal "angle:left_shoulder,left_elbow,left_wrist" --fps 24
reps: 6
avg ROM: 75.0   avg tempo: 0.89s
thresholds: low=107.0 high=143.0 (signal 80.0..170.0)
```

A pose estimator (MoveNet, BlazePose, MediaPipe, or an on-device multimodal model) emits a
set of named keypoints per video frame. Feed those frames in as JSON and `rep-counter`
turns them into a clean rep count — no ML runtime required on its side, and nothing leaves
your machine.

## How it works

1. **Pick a signal.** Either one coordinate of one keypoint (`y:nose` — the head dips on a
   push-up) or the **angle at a joint** formed by three keypoints
   (`angle:left_shoulder,left_elbow,left_wrist` — the elbow flexes and extends).
2. **Smooth** it (optional moving average) to tame jitter.
3. **Count** full down-and-up cycles with **hysteresis** (a low and a high threshold), so
   noise around one threshold can't double-count. Cycles below a minimum range-of-motion
   are ignored.

Each rep gets a start/bottom/end frame, its ROM, and (with `--fps`) its tempo in seconds.

## Input format

A JSON array of frames (or `{"frames": [...]}`). Each frame maps keypoint names to `[x, y]`
(an optional third confidence value is ignored):

```json
[
  {"nose": [0.50, 0.30], "left_shoulder": [0.0, 0.0], "left_elbow": [0.0, 1.0], "left_wrist": [0.34, 0.06]},
  {"nose": [0.50, 0.45], "left_shoulder": [0.0, 0.0], "left_elbow": [0.0, 1.0], "left_wrist": [0.77, 0.36]}
]
```

This is exactly the shape a pose model produces per frame, so you can pipe its output
straight in.

## Install

```bash
pip install -e .
```

(Or copy the `rep_counter/` package — no dependencies.)

## CLI

```bash
rep-counter signals frames.json                          # list keypoints present
rep-counter count frames.json --signal y:nose            # track vertical head position
rep-counter count frames.json --signal "angle:left_shoulder,left_elbow,left_wrist"
rep-counter count frames.json --signal y:nose --fps 30 --smooth 5 --verbose
rep-counter count frames.json --signal y:nose --low 0.4 --high 0.5   # explicit thresholds
rep-counter count frames.json --signal y:nose --json
cat frames.json | rep-counter count - --signal y:nose
```

| Flag | Meaning |
|------|---------|
| `--signal` | `y:KEY`, `x:KEY`, or `angle:A,B,C` (required) |
| `--fps` | frames per second → enables per-rep tempo |
| `--smooth N` | moving-average window (odd, e.g. 5) |
| `--min-rom V` | ignore cycles whose amplitude is below `V` |
| `--band F` | hysteresis band fraction (default 0.30) |
| `--low` / `--high` | explicit thresholds instead of derived ones |
| `--verbose` / `--json` | per-rep detail / machine-readable output |

## Library

```python
from rep_counter import extract_signal, smooth, count_reps

frames = json.load(open("pushups.json"))
signal = smooth(extract_signal(frames, "angle:left_shoulder,left_elbow,left_wrist"), 5)
result = count_reps(signal, fps=30, min_rom=20)
print(result.count, result.summary())
for rep in result.reps:
    print(rep.index, rep.rom, rep.duration_s)
```

## Pairs with caltrack

Use this to get the count, then log it with
[`caltrack`](https://github.com/Amarel-Taylor-Scott/caltrack):

```bash
reps=$(rep-counter count set.json --signal y:nose --json | python -c 'import sys,json;print(json.load(sys.stdin)["summary"]["reps"])')
caltrack add "1x$reps push-ups"
```

## Notes & limits

- **It counts; it doesn't see.** Pose estimation is upstream — bring keypoints from any
  model. This keeps `rep-counter` tiny, offline, and deterministic.
- Threshold auto-derivation assumes the clip is mostly the exercise. For noisy or
  multi-exercise clips, set `--low`/`--high` or raise `--min-rom`.
- Form quality / coaching cues are out of scope here — feed the per-rep metrics to a model
  for that (see the `caltrack` coaching hook).

## License

[MIT](LICENSE) © 2026 Amarel Taylor Scott
