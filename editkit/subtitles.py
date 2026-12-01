"""Minimal SRT parsing, shifting and conversion to WebVTT."""
from __future__ import annotations

import re
from dataclasses import dataclass

_TIME = r"(\d+):(\d{2}):(\d{2})[,.](\d{3})"
_LINE_RE = re.compile(rf"^{_TIME}\s*-->\s*{_TIME}")


@dataclass
class Cue:
    start_ms: int
    end_ms: int
    text: str


def _to_ms(h, m, s, ms) -> int:
    return ((int(h) * 60 + int(m)) * 60 + int(s)) * 1000 + int(ms)


def _fmt(ms: int, sep: str) -> str:
    ms = max(ms, 0)
    h, rest = divmod(ms, 3_600_000)
    m, rest = divmod(rest, 60_000)
    s, ms = divmod(rest, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{ms:03d}"


def parse_srt(content: str) -> list[Cue]:
    cues: list[Cue] = []
    blocks = re.split(r"\n\s*\n", content.replace("\r\n", "\n").lstrip("\ufeff").strip())
    for block in blocks:
        lines = block.split("\n")
        for i, line in enumerate(lines):
            m = _LINE_RE.match(line.strip())
            if m:
                g = m.groups()
                cues.append(Cue(_to_ms(*g[:4]), _to_ms(*g[4:]), "\n".join(lines[i + 1:])))
                break
    return cues


def shift(cues: list[Cue], offset_ms: int) -> list[Cue]:
    return [Cue(max(c.start_ms + offset_ms, 0), c.end_ms + offset_ms, c.text)
            for c in cues if c.end_ms + offset_ms > 0]


def to_srt(cues: list[Cue]) -> str:
    out = []
    for i, c in enumerate(cues, 1):
        out.append(f"{i}\n{_fmt(c.start_ms, ',')} --> {_fmt(c.end_ms, ',')}\n{c.text}\n")
    return "\n".join(out)


def to_vtt(cues: list[Cue]) -> str:
    out = ["WEBVTT\n"]
    for c in cues:
        out.append(f"{_fmt(c.start_ms, '.')} --> {_fmt(c.end_ms, '.')}\n{c.text}\n")
    return "\n".join(out)
