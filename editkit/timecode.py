"""Frame <-> timecode conversion, including SMPTE drop-frame (29.97 / 59.94)."""
from __future__ import annotations

import re

_TC_RE = re.compile(r"^(\d+):(\d{1,2}):(\d{1,2})([:;])(\d{1,3})$")


def _params(fps: float, drop: bool) -> tuple[int, int]:
    nominal = round(fps)
    if not drop:
        return nominal, 0
    if abs(fps - 29.97) > 0.01 and abs(fps - 59.94) > 0.01:
        raise ValueError("Drop-frame only applies to 29.97 and 59.94 fps")
    return nominal, 2 if nominal == 30 else 4


def frames_to_timecode(frames: int, fps: float = 25, drop: bool = False) -> str:
    if frames < 0:
        raise ValueError("frames must be >= 0")
    nominal, dropped = _params(fps, drop)
    if drop:
        per_min = nominal * 60 - dropped
        per_10min = per_min * 10 + dropped
        d, m = divmod(frames, per_10min)
        frames += 9 * dropped * d
        if m > dropped:
            frames += dropped * ((m - dropped) // per_min)
    ff = frames % nominal
    ss = (frames // nominal) % 60
    mm = (frames // (nominal * 60)) % 60
    hh = frames // (nominal * 3600)
    sep = ";" if drop else ":"
    return f"{hh:02d}:{mm:02d}:{ss:02d}{sep}{ff:02d}"


def timecode_to_frames(tc: str, fps: float = 25, drop: bool | None = None) -> int:
    match = _TC_RE.match(tc.strip())
    if not match:
        raise ValueError(f"Invalid timecode: {tc!r}")
    hh, mm, ss, sep, ff = int(match[1]), int(match[2]), int(match[3]), match[4], int(match[5])
    if drop is None:
        drop = sep == ";"
    nominal, dropped = _params(fps, drop)
    if ff >= nominal or ss >= 60 or mm >= 60:
        raise ValueError(f"Timecode out of range: {tc!r}")
    total_minutes = 60 * hh + mm
    frames = nominal * 3600 * hh + nominal * 60 * mm + nominal * ss + ff
    return frames - dropped * (total_minutes - total_minutes // 10)


def seconds_to_frames(seconds: float, fps: float = 25) -> int:
    return round(seconds * fps)


def frames_to_seconds(frames: int, fps: float = 25) -> float:
    return frames / fps
