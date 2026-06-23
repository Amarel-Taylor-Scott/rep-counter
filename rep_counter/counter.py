"""Count repetitions from a 1-D movement signal via hysteresis valley detection.

A rep is one full down-and-up cycle of the signal (e.g. an elbow angle going from
extended → flexed → extended). To avoid double-counting jitter, detection uses two
thresholds (a low and a high band): a rep completes when the signal dips below the
low band and then rises back above the high band, and only if the peak-to-valley
range of that cycle clears ``min_rom``.

Deterministic and pure-stdlib.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Rep:
    index: int               # 1-based rep number
    start_frame: int         # frame where this rep's cycle began
    bottom_frame: int        # frame at the valley (deepest point)
    end_frame: int           # frame where the cycle completed
    rom: float               # range of motion (peak - valley) for this rep
    duration_s: float | None # seconds, if fps was given


@dataclass
class CountResult:
    reps: list[Rep]
    low_threshold: float
    high_threshold: float
    signal_min: float
    signal_max: float

    @property
    def count(self) -> int:
        return len(self.reps)

    def summary(self) -> dict:
        roms = [r.rom for r in self.reps]
        durs = [r.duration_s for r in self.reps if r.duration_s is not None]
        return {
            "reps": self.count,
            "avg_rom": round(sum(roms) / len(roms), 2) if roms else 0.0,
            "avg_tempo_s": round(sum(durs) / len(durs), 2) if durs else None,
            "low_threshold": round(self.low_threshold, 2),
            "high_threshold": round(self.high_threshold, 2),
        }


def count_reps(signal: list[float], *, low: float | None = None,
               high: float | None = None, min_rom: float = 0.0,
               band: float = 0.30, fps: float | None = None) -> CountResult:
    """Count reps in ``signal``.

    ``low``/``high`` set the hysteresis thresholds explicitly; otherwise they are
    derived from the signal range using ``band`` (default: low = min + 30% of range,
    high = max - 30%). ``min_rom`` drops cycles whose amplitude is too small to be a
    real rep. ``fps`` enables per-rep tempo in seconds.
    """
    if len(signal) < 3:
        return CountResult([], 0.0, 0.0, 0.0, 0.0)
    smin, smax = min(signal), max(signal)
    rng = smax - smin
    if rng == 0:
        return CountResult([], smin, smax, smin, smax)

    low_thr = low if low is not None else smin + band * rng
    high_thr = high if high is not None else smax - band * rng
    if low_thr >= high_thr:                  # degenerate band -> fall back to mid split
        mid = smin + rng / 2
        low_thr, high_thr = mid - 1e-9, mid + 1e-9

    reps: list[Rep] = []
    in_valley = False
    valley_min = float("inf")
    valley_idx = 0
    peak_before = signal[0]
    rep_start = 0
    prev_end = 0

    for i, v in enumerate(signal):
        if not in_valley:
            if v > peak_before:
                peak_before = v
            if v <= low_thr:
                in_valley = True
                valley_min = v
                valley_idx = i
                rep_start = prev_end
        else:
            if v < valley_min:
                valley_min = v
                valley_idx = i
            if v >= high_thr:
                rom = peak_before - valley_min
                if rom >= min_rom:
                    dur = (i - prev_end) / fps if fps else None
                    reps.append(Rep(index=len(reps) + 1, start_frame=rep_start,
                                    bottom_frame=valley_idx, end_frame=i,
                                    rom=round(rom, 4),
                                    duration_s=round(dur, 3) if dur is not None else None))
                    prev_end = i
                in_valley = False
                peak_before = v

    return CountResult(reps, low_thr, high_thr, smin, smax)
