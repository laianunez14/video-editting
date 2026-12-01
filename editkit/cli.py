"""Command-line entry point: `editkit <command>`."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__, export, silence, subtitles, timecode


def _cmd_tc(a):
    if ":" in a.value or ";" in a.value:
        print(timecode.timecode_to_frames(a.value, a.fps, True if a.drop else None))
    elif a.value.isdigit():
        print(timecode.frames_to_timecode(int(a.value), a.fps, a.drop))
    else:
        frames = timecode.seconds_to_frames(float(a.value), a.fps)
        print(timecode.frames_to_timecode(frames, a.fps, a.drop))


def _cmd_srt(a):
    cues = subtitles.parse_srt(Path(a.input).read_text(encoding="utf-8-sig"))
    if a.action == "shift":
        cues = subtitles.shift(cues, int(round(a.seconds * 1000)))
        text, ext = subtitles.to_srt(cues), ".srt"
    else:
        text, ext = subtitles.to_vtt(cues), ".vtt"
    out = Path(a.output) if a.output else Path(a.input).with_suffix(f".{a.action}{ext}")
    out.write_text(text, encoding="utf-8")
    print(f"Wrote {out}")


def _cmd_export(a):
    if a.list:
        for name, p in export.PRESETS.items():
            print(f"{name:10} {p['desc']}")
        return 0
    if not a.inputs:
        raise ValueError("No input files given")
    status = 0
    for src in map(Path, a.inputs):
        dst = src.with_name(f"{src.stem}_{a.preset}.mp4")
        cmd = export.build_command(src, dst, a.preset)
        if a.dry_run:
            print(" ".join(cmd))
        else:
            status |= export.run(cmd)
    return status


def _cmd_silence(a):
    spans = silence.detect(Path(a.input), a.noise, a.min)
    for s, e in spans:
        print(f"{s:9.2f} -> {e:9.2f}  ({e - s:.2f}s)")
    print(f"{len(spans)} silent section(s)")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="editkit", description="Tools for video editors")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="cmd", required=True)

    t = sub.add_parser("tc", help="convert frames / seconds / timecode")
    t.add_argument("value", help="frame count, seconds (e.g. 12.5) or timecode (HH:MM:SS:FF)")
    t.add_argument("--fps", type=float, default=25)
    t.add_argument("--drop", action="store_true", help="drop-frame (29.97 / 59.94 only)")
    t.set_defaults(fn=_cmd_tc)

    s = sub.add_parser("srt", help="shift an SRT or convert it to WebVTT")
    s.add_argument("action", choices=["shift", "vtt"])
    s.add_argument("input")
    s.add_argument("--seconds", type=float, default=0, help="offset for shift (can be negative)")
    s.add_argument("-o", "--output")
    s.set_defaults(fn=_cmd_srt)

    e = sub.add_parser("export", help="batch export with delivery presets (needs ffmpeg)")
    e.add_argument("preset", nargs="?", default="landscape")
    e.add_argument("inputs", nargs="*")
    e.add_argument("--list", action="store_true", help="list presets")
    e.add_argument("--dry-run", action="store_true", help="print commands only")
    e.set_defaults(fn=_cmd_export)

    z = sub.add_parser("silence", help="list silent sections (needs ffmpeg)")
    z.add_argument("input")
    z.add_argument("--noise", type=float, default=-30, help="threshold in dB")
    z.add_argument("--min", type=float, default=0.5, help="minimum silence in seconds")
    z.set_defaults(fn=_cmd_silence)

    args = p.parse_args(argv)
    try:
        return args.fn(args) or 0
    except (ValueError, FileNotFoundError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
