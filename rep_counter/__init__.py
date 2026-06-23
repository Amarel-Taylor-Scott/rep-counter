"""rep-counter — count calisthenics reps from pose-keypoint signals (pure stdlib)."""

from __future__ import annotations

from .__version__ import __version__
from .counter import CountResult, Rep, count_reps
from .features import (available_keypoints, extract_signal, joint_angle,
                       parse_spec, smooth)

__all__ = [
    "__version__", "count_reps", "CountResult", "Rep",
    "extract_signal", "joint_angle", "smooth", "parse_spec", "available_keypoints",
]
