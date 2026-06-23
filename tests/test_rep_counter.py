"""Offline tests for rep counting and pose-signal extraction."""

from __future__ import annotations

import math

from rep_counter import (count_reps, extract_signal, joint_angle, parse_spec,
                         smooth)


def cosine(reps: int, per: int = 20, lo: float = 90, hi: float = 170) -> list[float]:
    amp = (hi - lo) / 2
    mid = lo + amp
    n = reps * per
    return [mid + amp * math.cos(2 * math.pi * i / per) for i in range(n + 1)]


def test_counts_clean_cycles():
    for reps in (1, 3, 5, 8):
        result = count_reps(cosine(reps))
        assert result.count == reps, f"expected {reps}, got {result.count}"


def test_flat_signal_zero_reps():
    assert count_reps([130.0] * 50).count == 0


def test_too_short_zero_reps():
    assert count_reps([1.0, 2.0]).count == 0


def test_joint_angle():
    # right angle at the origin
    assert abs(joint_angle((1, 0), (0, 0), (0, 1)) - 90.0) < 1e-6
    # straight line -> 180
    assert abs(joint_angle((-1, 0), (0, 0), (1, 0)) - 180.0) < 1e-6
    # collinear same side -> 0
    assert abs(joint_angle((1, 0), (0, 0), (2, 0)) - 0.0) < 1e-6


def test_extract_coord_and_angle():
    frames = [
        {"nose": [0.5, 0.3], "a": [1, 0], "b": [0, 0], "c": [0, 1]},
        {"nose": [0.5, 0.6], "a": [1, 0], "b": [0, 0], "c": [1, 0]},
    ]
    assert extract_signal(frames, "y:nose") == [0.3, 0.6]
    angles = extract_signal(frames, "angle:a,b,c")
    assert abs(angles[0] - 90.0) < 1e-6 and abs(angles[1] - 0.0) < 1e-6


def test_extract_carry_forward_missing_keypoint():
    frames = [{"nose": [0, 0.3]}, {"other": [0, 0]}, {"nose": [0, 0.5]}]
    # middle frame missing 'nose' -> carries the previous value 0.3
    assert extract_signal(frames, "y:nose") == [0.3, 0.3, 0.5]


def test_smoothing_preserves_count_under_noise():
    sig = cosine(5)
    noisy = [v + (3 if i % 2 == 0 else -3) for i, v in enumerate(sig)]  # ±3 jitter
    assert count_reps(smooth(noisy, 5)).count == 5


def test_min_rom_filters_small_cycles():
    sig = [100, 40, 100, 80, 100]      # one big dip (rom 60), one small (rom 20)
    full = count_reps(sig, low=85, high=95, min_rom=0)
    assert full.count == 2
    filtered = count_reps(sig, low=85, high=95, min_rom=30)
    assert filtered.count == 1
    assert filtered.reps[0].rom == 60


def test_explicit_thresholds():
    sig = cosine(4)
    r = count_reps(sig, low=110, high=150)
    assert r.count == 4
    assert r.low_threshold == 110 and r.high_threshold == 150


def test_tempo_with_fps():
    r = count_reps(cosine(3, per=20), fps=20.0)   # ~1 second per rep
    s = r.summary()
    assert s["reps"] == 3
    assert s["avg_tempo_s"] is not None and 0.5 < s["avg_tempo_s"] < 1.5
    assert all(rep.duration_s is not None for rep in r.reps)


def test_summary_fields_and_rom():
    r = count_reps(cosine(2))
    s = r.summary()
    assert set(s) == {"reps", "avg_rom", "avg_tempo_s", "low_threshold", "high_threshold"}
    assert s["avg_rom"] > 0


def test_parse_spec_errors():
    assert parse_spec("y:nose") == ("coord", "y", ["nose"])
    assert parse_spec("angle:a,b,c") == ("angle", None, ["a", "b", "c"])
    for bad in ["z:nose", "angle:a,b", "foo"]:
        try:
            parse_spec(bad)
            assert False, f"expected error for {bad}"
        except ValueError:
            pass
