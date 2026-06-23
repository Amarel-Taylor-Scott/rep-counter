"""rep-counter CLI — count reps from a JSON stream of pose keypoints."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .__version__ import __version__
from .counter import count_reps
from .features import available_keypoints, extract_signal, smooth


def _load_frames(path: str) -> list[dict]:
    text = sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8")
    data = json.loads(text)
    if isinstance(data, dict) and "frames" in data:
        data = data["frames"]
    if not isinstance(data, list):
        raise ValueError("expected a JSON array of frames (or {\"frames\": [...]})")
    return data


def cmd_count(args: argparse.Namespace) -> int:
    try:
        frames = _load_frames(args.frames)
        signal = extract_signal(frames, args.signal)
    except (OSError, ValueError, json.JSONDecodeError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    signal = smooth(signal, args.smooth)
    result = count_reps(signal, low=args.low, high=args.high,
                        min_rom=args.min_rom, band=args.band, fps=args.fps)
    if args.json:
        print(json.dumps({
            "summary": result.summary(),
            "reps": [vars(r) for r in result.reps],
        }, indent=2))
        return 0
    s = result.summary()
    print(f"reps: {s['reps']}")
    print(f"avg ROM: {s['avg_rom']}" + (f"   avg tempo: {s['avg_tempo_s']}s"
                                        if s["avg_tempo_s"] is not None else ""))
    print(f"thresholds: low={s['low_threshold']} high={s['high_threshold']} "
          f"(signal {result.signal_min:.1f}..{result.signal_max:.1f})")
    if args.verbose:
        for r in result.reps:
            extra = f"  tempo {r.duration_s}s" if r.duration_s is not None else ""
            print(f"  rep {r.index}: frames {r.start_frame}->{r.end_frame} "
                  f"(bottom {r.bottom_frame})  ROM {r.rom}{extra}")
    return 0


def cmd_signals(args: argparse.Namespace) -> int:
    try:
        frames = _load_frames(args.frames)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    keys = available_keypoints(frames)
    print(f"{len(frames)} frame(s); keypoints:")
    for k in keys:
        print(f"  {k}")
    return 0


def cmd_version(_: argparse.Namespace) -> int:
    print(f"rep-counter {__version__}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="rep-counter",
        description="Count calisthenics reps from a JSON stream of pose keypoints.",
    )
    p.add_argument("-V", "--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="command")

    pc = sub.add_parser("count", help="Count reps from frames")
    pc.add_argument("frames", help="JSON file of frames, or '-' for stdin")
    pc.add_argument("--signal", required=True,
                    help="Signal spec: 'y:nose', 'x:left_wrist', or 'angle:a,b,c'")
    pc.add_argument("--fps", type=float, default=None, help="Frames per second (enables tempo)")
    pc.add_argument("--smooth", type=int, default=1, help="Moving-average window (odd, e.g. 5)")
    pc.add_argument("--min-rom", type=float, default=0.0, help="Ignore cycles below this amplitude")
    pc.add_argument("--band", type=float, default=0.30, help="Hysteresis band fraction (0-0.5)")
    pc.add_argument("--low", type=float, default=None, help="Explicit low threshold")
    pc.add_argument("--high", type=float, default=None, help="Explicit high threshold")
    pc.add_argument("--json", action="store_true", help="Emit JSON")
    pc.add_argument("--verbose", action="store_true", help="Print per-rep detail")
    pc.set_defaults(func=cmd_count)

    ps = sub.add_parser("signals", help="List keypoints present in the frames")
    ps.add_argument("frames")
    ps.set_defaults(func=cmd_signals)

    sub.add_parser("version", help="Print version").set_defaults(func=cmd_version)
    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    if not getattr(args, "command", None):
        parser.print_help()
        sys.exit(0)
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
