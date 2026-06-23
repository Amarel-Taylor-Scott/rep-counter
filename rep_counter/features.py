"""Turn a stream of pose keypoints into a 1-D signal to count reps from.

A pose model (on-device or otherwise) emits, per video frame, a set of named
keypoints with image coordinates. This module extracts a single scalar per frame —
either one coordinate of one keypoint, or the angle at a joint formed by three
keypoints — and offers light smoothing. Everything is pure stdlib (``math``).

Frame format (a list of frames)::

    [{"left_shoulder": [x, y], "left_elbow": [x, y], "left_wrist": [x, y]}, ...]

Coordinates may be 2- or 3-tuples (the optional third value, a confidence score, is
ignored here).
"""

from __future__ import annotations

import math


def joint_angle(a, b, c) -> float:
    """Angle in degrees at vertex ``b`` formed by points ``a-b-c``."""
    ux, uy = a[0] - b[0], a[1] - b[1]
    wx, wy = c[0] - b[0], c[1] - b[1]
    nu = math.hypot(ux, uy)
    nw = math.hypot(wx, wy)
    if nu == 0 or nw == 0:
        return 0.0
    cos = (ux * wx + uy * wy) / (nu * nw)
    cos = max(-1.0, min(1.0, cos))
    return math.degrees(math.acos(cos))


def parse_spec(spec: str):
    """Parse a signal spec: 'y:nose', 'x:left_wrist', or 'angle:a,b,c'."""
    kind, _, rest = spec.partition(":")
    kind = kind.strip().lower()
    if kind in ("x", "y"):
        return ("coord", kind, [rest.strip()])
    if kind == "angle":
        names = [n.strip() for n in rest.split(",") if n.strip()]
        if len(names) != 3:
            raise ValueError("angle spec needs exactly 3 keypoints: 'angle:a,b,c'")
        return ("angle", None, names)
    raise ValueError(f"unknown signal kind {kind!r} (use x:, y:, or angle:)")


def extract_signal(frames: list[dict], spec: str) -> list[float]:
    """Extract a per-frame scalar signal. Missing keypoints carry the last value."""
    kind, axis, names = parse_spec(spec)
    out: list[float] = []
    last: float | None = None
    for frame in frames:
        value = None
        if all(n in frame for n in names):
            if kind == "coord":
                idx = 0 if axis == "x" else 1
                value = float(frame[names[0]][idx])
            else:
                a, b, c = (frame[n] for n in names)
                value = joint_angle(a, b, c)
        if value is None:
            if last is None:
                continue                 # skip leading frames with no data yet
            value = last
        last = value
        out.append(value)
    return out


def smooth(signal: list[float], window: int = 1) -> list[float]:
    """Centered moving average. ``window<=1`` returns the signal unchanged."""
    if window <= 1 or len(signal) <= 2:
        return list(signal)
    half = window // 2
    out = []
    n = len(signal)
    for i in range(n):
        lo = max(0, i - half)
        hi = min(n, i + half + 1)
        chunk = signal[lo:hi]
        out.append(sum(chunk) / len(chunk))
    return out


def available_keypoints(frames: list[dict]) -> list[str]:
    keys: set[str] = set()
    for f in frames:
        keys.update(f.keys())
    return sorted(keys)
