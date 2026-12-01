"""Build ffmpeg commands for common delivery formats."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

_BASE = ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
         "-movflags", "+faststart"]

PRESETS: dict[str, dict] = {
    "vertical": {
        "desc": "9:16, 1080x1920 centre crop (Reels, TikTok, Shorts)",
        "vf": "crop=min(iw\\,ih*9/16):min(ih\\,iw*16/9),scale=1080:1920",
        "args": ["-crf", "18", "-preset", "medium"],
    },
    "square": {
        "desc": "1:1, 1080x1080 centre crop",
        "vf": "crop=min(iw\\,ih):min(iw\\,ih),scale=1080:1080",
        "args": ["-crf", "18", "-preset", "medium"],
    },
    "landscape": {
        "desc": "16:9, 1920 wide, high quality",
        "vf": "scale=1920:-2",
        "args": ["-crf", "17", "-preset", "slow"],
    },
    "proxy": {
        "desc": "960 wide, small and fast, for offline editing",
        "vf": "scale=960:-2",
        "args": ["-crf", "28", "-preset", "veryfast"],
    },
}


def build_command(src: Path, dst: Path, preset: str) -> list[str]:
    if preset not in PRESETS:
        raise ValueError(f"Unknown preset {preset!r}. Choose from: {', '.join(PRESETS)}")
    p = PRESETS[preset]
    return ["ffmpeg", "-y", "-i", str(src), "-vf", p["vf"], *_BASE, *p["args"], str(dst)]


def require_ffmpeg() -> None:
    if shutil.which("ffmpeg") is None:
        raise SystemExit("ffmpeg not found. Install it from https://ffmpeg.org/download.html")


def run(cmd: list[str]) -> int:
    require_ffmpeg()
    return subprocess.run(cmd).returncode
