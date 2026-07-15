from __future__ import annotations

import subprocess
from pathlib import Path

import imageio_ffmpeg
import pytest

from app.converter import (
    ConversionOptions,
    MediaError,
    build_command,
    convert_video,
    probe_video,
)


def test_options_apply_defaults_and_validate_bounds():
    options = ConversionOptions.from_payload({}, 8.0)
    assert options == ConversionOptions(start=0, end=5, width=480, fps=12, quality="balanced")

    with pytest.raises(MediaError, match="晚于"):
        ConversionOptions.from_payload({"start": 4, "end": 2}, 8.0)
    long_clip = ConversionOptions.from_payload({"start": 2, "end": 62}, 90.0)
    assert long_clip.duration == 60
    with pytest.raises(MediaError, match="视频时长"):
        ConversionOptions.from_payload({"start": 0, "end": 91}, 90.0)
    with pytest.raises(MediaError, match="宽度"):
        ConversionOptions.from_payload({"width": 481}, 8.0)
    with pytest.raises(MediaError, match="帧率"):
        ConversionOptions.from_payload({"fps": 60}, 8.0)


def test_command_contains_only_validated_values(tmp_path):
    options = ConversionOptions(1.25, 4.75, 640, 15, "high")
    command = build_command(tmp_path / "in.mp4", tmp_path / "out.gif", options)
    filter_value = command[command.index("-filter_complex") + 1]
    assert command[command.index("-ss") + 1] == "1.250"
    assert command[command.index("-t") + 1] == "3.500"
    assert "fps=15" in filter_value
    assert "scale=640:-2" in filter_value
    assert "max_colors=256" in filter_value


def test_real_ffmpeg_probe_and_conversion(tmp_path):
    source = tmp_path / "sample.mp4"
    result = tmp_path / "sample.gif"
    subprocess.run(
        [
            imageio_ffmpeg.get_ffmpeg_exe(),
            "-y",
            "-f",
            "lavfi",
            "-i",
            "testsrc2=size=320x180:rate=15",
            "-t",
            "1.2",
            "-pix_fmt",
            "yuv420p",
            str(source),
        ],
        check=True,
        capture_output=True,
    )

    metadata = probe_video(source)
    convert_video(source, result, ConversionOptions(0, 1, 320, 10, "compact"))

    assert metadata.width == 320
    assert metadata.height == 180
    assert 1.1 <= metadata.duration <= 1.3
    assert result.stat().st_size > 1000
    assert result.read_bytes()[:6] in {b"GIF87a", b"GIF89a"}
