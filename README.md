# editkit

Small, dependency-free command-line tools for video editors. Pure Python 3.10+;
`ffmpeg` is only needed for the `export` and `silence` commands.

## Install

```bash
git clone https://github.com/<your-user>/editkit.git
cd editkit
pip install .
```

Or run without installing: `python -m editkit --help`.

## Tools

### `tc`: timecode converter
Frames, seconds and timecode, with SMPTE drop-frame support.

```bash
editkit tc 1800 --fps 29.97 --drop      # 00:01:00;02
editkit tc 00:01:00:00 --fps 25         # 1500
editkit tc 12.5 --fps 24                # 00:00:12:12
```

### `srt`: subtitle utilities
```bash
editkit srt shift captions.srt --seconds 1.5     # delay by 1.5 s (negative to advance)
editkit srt vtt captions.srt -o captions.vtt     # convert to WebVTT
```

### `export`: delivery presets (needs ffmpeg)
```bash
editkit export --list
editkit export vertical clip1.mov clip2.mov      # -> clip1_vertical.mp4, ...
editkit export proxy *.mov --dry-run             # print the ffmpeg commands only
```

| Preset      | Result                                   |
|-------------|------------------------------------------|
| `vertical`  | 9:16, 1080x1920 centre crop              |
| `square`    | 1:1, 1080x1080 centre crop               |
| `landscape` | 16:9, 1920 wide, high quality            |
| `proxy`     | 960 wide, small and fast for offline use |

### `silence`: find dead air (needs ffmpeg)
```bash
editkit silence interview.wav --noise -35 --min 0.8
```

## Develop

```bash
python -m unittest discover -s tests -v
```

Presets live in `editkit/export.py`; adding one is a single dictionary entry.

## Contributing

Issues and pull requests are welcome. Please add a test for new behaviour.

## License

MIT
