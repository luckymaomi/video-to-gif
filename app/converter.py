from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import imageio_ffmpeg


class MediaError(ValueError):
    pass


@dataclass(frozen=True)
class VideoMetadata:
    duration: float
    width: int
    height: int
    fps: float

    def to_dict(self) -> dict[str, float | int]:
        return {
            "duration": round(self.duration, 3),
            "width": self.width,
            "height": self.height,
            "fps": round(self.fps, 2),
        }


@dataclass(frozen=True)
class ConversionOptions:
    start: float
    end: float
    width: int
    fps: int
    quality: str

    @property
    def duration(self) -> float:
        return self.end - self.start

    @classmethod
    def from_payload(cls, payload: dict, media_duration: float) -> "ConversionOptions":
        try:
            start = float(payload.get("start", 0))
            end = float(payload.get("end", min(media_duration, 5)))
            width = int(payload.get("width", 480))
            fps = int(payload.get("fps", 12))
            quality = str(payload.get("quality", "balanced"))
        except (TypeError, ValueError) as exc:
            raise MediaError("转换参数格式无效。") from exc

        if start < 0 or end <= start:
            raise MediaError("结束时间必须晚于开始时间。")
        if end > media_duration + 0.05:
            raise MediaError("结束时间不能超过视频时长。")
        if end - start > 30:
            raise MediaError("单次最多转换 30 秒视频。")
        if width not in {320, 480, 640, 800, 960, 1280}:
            raise MediaError("输出宽度不在允许范围内。")
        if fps not in {8, 10, 12, 15, 20, 24}:
            raise MediaError("帧率不在允许范围内。")
        if quality not in {"compact", "balanced", "high"}:
            raise MediaError("质量选项无效。")
        return cls(start=start, end=end, width=width, fps=fps, quality=quality)


def probe_video(path: Path) -> VideoMetadata:
    reader = None
    try:
        reader = imageio_ffmpeg.read_frames(str(path), pix_fmt="rgb24")
        metadata = next(reader)
    except Exception as exc:
        raise MediaError("无法读取该视频，请确认文件未损坏且格式受支持。") from exc
    finally:
        if reader is not None:
            reader.close()

    size = metadata.get("size") or metadata.get("source_size")
    duration = float(metadata.get("duration") or 0)
    fps = float(metadata.get("fps") or 0)
    if not size or len(size) != 2 or duration <= 0:
        raise MediaError("视频缺少可用的画面尺寸或时长信息。")
    return VideoMetadata(duration=duration, width=int(size[0]), height=int(size[1]), fps=fps)


def _filter_for(options: ConversionOptions) -> str:
    quality = {
        "compact": (128, "bayer:bayer_scale=4"),
        "balanced": (192, "sierra2_4a"),
        "high": (256, "sierra2_4a"),
    }
    colors, dither = quality[options.quality]
    return (
        f"fps={options.fps},scale={options.width}:-2:flags=lanczos,"
        "split[frames][palette_input];"
        f"[palette_input]palettegen=max_colors={colors}:stats_mode=diff[palette];"
        f"[frames][palette]paletteuse=dither={dither}:diff_mode=rectangle"
    )


def build_command(input_path: Path, output_path: Path, options: ConversionOptions) -> list[str]:
    return [
        imageio_ffmpeg.get_ffmpeg_exe(),
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-progress",
        "pipe:1",
        "-nostats",
        "-ss",
        f"{options.start:.3f}",
        "-t",
        f"{options.duration:.3f}",
        "-i",
        str(input_path),
        "-filter_complex",
        _filter_for(options),
        "-an",
        "-loop",
        "0",
        str(output_path),
    ]


def convert_video(
    input_path: Path,
    output_path: Path,
    options: ConversionOptions,
    on_progress: Callable[[int], None] | None = None,
) -> None:
    command = build_command(input_path, output_path, options)
    process = subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0,
    )
    output_lines: list[str] = []
    duration_us = max(options.duration * 1_000_000, 1)
    assert process.stdout is not None
    for raw_line in process.stdout:
        line = raw_line.strip()
        if line.startswith("out_time_us="):
            try:
                ratio = int(line.split("=", 1)[1]) / duration_us
                if on_progress:
                    on_progress(min(96, max(5, round(ratio * 96))))
            except ValueError:
                pass
        elif line and not re.match(r"^[a-z_]+=", line):
            output_lines.append(line)

    return_code = process.wait()
    if return_code != 0:
        output_path.unlink(missing_ok=True)
        detail = " ".join(output_lines[-4:]).strip()
        raise MediaError(detail or "FFmpeg 转换失败。")
    if not output_path.exists() or output_path.stat().st_size < 16:
        raise MediaError("转换未生成有效的 GIF 文件。")
    with output_path.open("rb") as result:
        if result.read(6) not in {b"GIF87a", b"GIF89a"}:
            output_path.unlink(missing_ok=True)
            raise MediaError("转换结果不是有效的 GIF 文件。")
    if on_progress:
        on_progress(100)

