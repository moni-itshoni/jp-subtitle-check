# jp-subtitle-check

A Python command-line tool for checking Japanese SRT subtitles before exporting a video.

```sh
python check_srt.py example.srt
python check_srt.py subtitles.srt --max-cps 10 --max-line-length 20
```

Requires Python 3.9 or later. The tool accepts UTF-8 SRT files with or without a BOM and reports the start time and block number for each warning.

- **OVERLAP** A cue starts before an earlier cue ends.
- **SPEED** A cue exceeds the configured characters per second, 12 by default.
- **LENGTH** A line exceeds the configured character limit, 24 by default.

Character counts exclude whitespace and common SRT formatting tags. Counts use Unicode code points after NFC normalization, so they measure text length rather than rendered width. Adjust the defaults to suit the video and audience.

Exit codes are 0 for a clean file, 1 for warnings, and 2 for invalid input or usage.
