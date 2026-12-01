import unittest
from pathlib import Path

from editkit import export, silence, subtitles, timecode


class TimecodeTests(unittest.TestCase):
    def test_non_drop_roundtrip(self):
        for f in (0, 1, 24, 25, 1499, 90000):
            tc = timecode.frames_to_timecode(f, 25)
            self.assertEqual(timecode.timecode_to_frames(tc, 25), f)

    def test_drop_frame_minute_boundary(self):
        self.assertEqual(timecode.frames_to_timecode(1799, 29.97, True), "00:00:59;29")
        self.assertEqual(timecode.frames_to_timecode(1800, 29.97, True), "00:01:00;02")

    def test_drop_frame_tenth_minute_not_dropped(self):
        self.assertEqual(timecode.frames_to_timecode(17982, 29.97, True), "00:10:00;00")

    def test_drop_frame_roundtrip(self):
        for f in range(0, 200000, 997):
            tc = timecode.frames_to_timecode(f, 29.97, True)
            self.assertEqual(timecode.timecode_to_frames(tc, 29.97), f)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            timecode.timecode_to_frames("00:00:00:30", 25)
        with self.assertRaises(ValueError):
            timecode.frames_to_timecode(10, 25, True)


SRT = "1\n00:00:01,000 --> 00:00:02,500\nHola\n\n2\n00:00:03,000 --> 00:00:04,000\nAdéu\nmón\n"


class SubtitleTests(unittest.TestCase):
    def test_parse_and_shift(self):
        cues = subtitles.shift(subtitles.parse_srt(SRT), 1500)
        self.assertEqual(len(cues), 2)
        self.assertEqual(cues[0].start_ms, 2500)
        self.assertIn("00:00:02,500 --> 00:00:04,000", subtitles.to_srt(cues))

    def test_negative_shift_drops_cues(self):
        cues = subtitles.shift(subtitles.parse_srt(SRT), -2800)
        self.assertEqual(len(cues), 1)
        self.assertEqual(cues[0].start_ms, 200)

    def test_negative_shift_clamps_start_at_zero(self):
        cues = subtitles.shift(subtitles.parse_srt(SRT), -1500)
        self.assertEqual((cues[0].start_ms, cues[0].end_ms), (0, 1000))

    def test_vtt(self):
        vtt = subtitles.to_vtt(subtitles.parse_srt(SRT))
        self.assertTrue(vtt.startswith("WEBVTT"))
        self.assertIn("00:00:01.000 --> 00:00:02.500", vtt)


class ExportAndSilenceTests(unittest.TestCase):
    def test_command(self):
        cmd = export.build_command(Path("a.mov"), Path("a_vertical.mp4"), "vertical")
        self.assertEqual(cmd[0], "ffmpeg")
        self.assertIn("scale=1080:1920", cmd[cmd.index("-vf") + 1])

    def test_unknown_preset(self):
        with self.assertRaises(ValueError):
            export.build_command(Path("a"), Path("b"), "nope")

    def test_parse_silencedetect(self):
        log = ("[silencedetect @ 0x1] silence_start: 1.5\n"
               "[silencedetect @ 0x1] silence_end: 3.25 | silence_duration: 1.75\n")
        self.assertEqual(silence.parse_silencedetect(log), [(1.5, 3.25)])


if __name__ == "__main__":
    unittest.main()
