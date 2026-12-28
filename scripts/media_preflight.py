#!/usr/bin/env python3
"""Read-only ffprobe inspection and optional full decode scan for media files."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any


def _run_json(command: list[str]) -> dict[str, Any]:
    completed = subprocess.run(command, capture_output=True, text=True, check=False)
    if completed.returncode != 0:
        message = completed.stderr.strip() or completed.stdout.strip() or "command failed"
        raise RuntimeError(message)
    return json.loads(completed.stdout)


def _rate(value: Any) -> float | None:
    if value in (None, "", "0/0"):
        return None
    try:
        return round(float(Fraction(str(value))), 6)
    except (ValueError, ZeroDivisionError):
        return None


def _number(value: Any) -> float | int | None:
    if value in (None, "", "N/A"):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return int(number) if number.is_integer() else number


def _stream_summary(stream: dict[str, Any]) -> dict[str, Any]:
    codec_type = stream.get("codec_type")
    result: dict[str, Any] = {
        "index": stream.get("index"),
        "type": codec_type,
        "codec": stream.get("codec_name"),
        "codec_long_name": stream.get("codec_long_name"),
        "duration_seconds": _number(stream.get("duration")),
        "bit_rate": _number(stream.get("bit_rate")),
        "language": (stream.get("tags") or {}).get("language"),
    }
    if codec_type == "video":
        result.update(
            {
                "width": stream.get("width"),
                "height": stream.get("height"),
                "pixel_format": stream.get("pix_fmt"),
                "frame_rate": _rate(stream.get("avg_frame_rate") or stream.get("r_frame_rate")),
                "field_order": stream.get("field_order"),
                "color_space": stream.get("color_space"),
                "color_transfer": stream.get("color_transfer"),
                "color_primaries": stream.get("color_primaries"),
            }
        )
    elif codec_type == "audio":
        result.update(
            {
                "sample_rate": _number(stream.get("sample_rate")),
                "channels": stream.get("channels"),
                "channel_layout": stream.get("channel_layout"),
            }
        )
    return {key: value for key, value in result.items() if value is not None}


def inspect_media(path: Path, ffprobe: str) -> dict[str, Any]:
    payload = _run_json(
        [
            ffprobe,
            "-v",
            "error",
            "-show_format",
            "-show_streams",
            "-of",
            "json",
            str(path),
        ]
    )
    streams = [_stream_summary(stream) for stream in payload.get("streams", [])]
    fmt = payload.get("format") or {}
    warnings: list[str] = []
    if not any(stream.get("type") == "video" for stream in streams):
        warnings.append("No video stream detected.")
    if not any(stream.get("type") == "audio" for stream in streams):
        warnings.append("No audio stream detected; original spoken audio may be missing.")
    return {
        "path": str(path.resolve()),
        "size_bytes": path.stat().st_size,
        "format": fmt.get("format_name"),
        "format_long_name": fmt.get("format_long_name"),
        "duration_seconds": _number(fmt.get("duration")),
        "bit_rate": _number(fmt.get("bit_rate")),
        "streams": streams,
        "warnings": warnings,
    }


def decode_scan(path: Path, ffmpeg: str) -> dict[str, Any]:
    command = [
        ffmpeg,
        "-hide_banner",
        "-v",
        "error",
        "-i",
        str(path),
        "-map",
        "0:v?",
        "-map",
        "0:a?",
        "-f",
        "null",
        "-",
    ]
    completed = subprocess.run(command, capture_output=True, text=True, check=False)
    errors = [line for line in completed.stderr.splitlines() if line.strip()]
    return {"ok": completed.returncode == 0 and not errors, "return_code": completed.returncode, "errors": errors}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("media", type=Path, help="Media file to inspect")
    parser.add_argument("--ffprobe", help="Path to ffprobe (defaults to PATH)")
    parser.add_argument("--ffmpeg", help="Path to ffmpeg (defaults to PATH)")
    parser.add_argument("--decode-scan", action="store_true", help="Decode all video/audio packets with ffmpeg")
    parser.add_argument("--pretty", action="store_true", help="Pretty-print JSON")
    args = parser.parse_args()

    if not args.media.is_file():
        print(f"error: media file not found: {args.media}", file=sys.stderr)
        return 2
    ffprobe = args.ffprobe or shutil.which("ffprobe")
    if not ffprobe:
        print("error: ffprobe was not found; install FFmpeg or pass --ffprobe", file=sys.stderr)
        return 2

    try:
        report = inspect_media(args.media, ffprobe)
    except (RuntimeError, json.JSONDecodeError, OSError) as error:
        print(f"error: ffprobe failed: {error}", file=sys.stderr)
        return 2

    exit_code = 0
    if args.decode_scan:
        ffmpeg = args.ffmpeg or shutil.which("ffmpeg")
        if not ffmpeg:
            print("error: ffmpeg was not found; install FFmpeg or pass --ffmpeg", file=sys.stderr)
            return 2
        report["decode_scan"] = decode_scan(args.media, ffmpeg)
        if not report["decode_scan"]["ok"]:
            exit_code = 3

    print(json.dumps(report, ensure_ascii=False, indent=2 if args.pretty else None, sort_keys=args.pretty))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
