# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-06-23

### Added
- Signal extraction from pose-keypoint frames: a single coordinate (`y:nose`, `x:wrist`)
  or a joint angle (`angle:a,b,c`), with carry-forward for missing keypoints and an
  optional moving-average smoother.
- Deterministic rep counting via hysteresis valley detection, with per-rep range-of-motion,
  bottom/start/end frames, minimum-ROM filtering, and optional tempo (with `--fps`).
- CLI `rep-counter`: `count`, `signals`, `version`; text or JSON output.
- Library API: `extract_signal`, `joint_angle`, `smooth`, `count_reps`, `CountResult`,
  `Rep`.
- Pure-standard-library implementation (math + json + argparse), offline test suite on
  synthetic signals, and CI on Python 3.10–3.12.

[0.1.0]: https://github.com/Amarel-Taylor-Scott/rep-counter/releases/tag/v0.1.0
