"""Detect silent sections with ffmpeg's silencedetect filter."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

from .export import require_ffmpeg

_START = re.compile(r"silence_start: (-?[\d.]+)")
_END = re.compile(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)")


def parse_silencedetect(stderr: str) -> list[tuple[float, float]]:
    spans, start = [], None
    for line in stderr.splitlines():
        if (m := _START.search(line)):
            start = max(float(m[1]), 0.0)
        elif (m := _END.search(line)) and start is not None:
            spans.append((start, float(m[1])))
            start = None
    return spans


def detect(src: Path, noise_db: float = -30, min_duration: float = 0.5) -> list[tuple[float, float]]:
    require_ffmpeg()
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-i", str(src), "-vn",
           "-af", f"silencedetect=noise={noise_db}dB:d={min_duration}", "-f", "null", "-"]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return parse_silencedetect(result.stderr)
