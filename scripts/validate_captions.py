#!/usr/bin/env python3
"""Validate single-line JSON and SRT captions for ordering, overlap, and length."""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any


SRT_TIME = re.compile(
    r"^(?P<sh>\d{2}):(?P<sm>\d{2}):(?P<ss>\d{2})[,.](?P<sms>\d{3})\s+-->\s+"
    r"(?P<eh>\d{2}):(?P<em>\d{2}):(?P<es>\d{2})[,.](?P<ems>\d{3})"
)


@dataclass
class Caption:
    start_ms: int
    end_ms: int
    text: str
    label: str


def _ms(hours: str, minutes: str, seconds: str, millis: str) -> int:
    return (((int(hours) * 60) + int(minutes)) * 60 + int(seconds)) * 1000 + int(millis)


def parse_srt(path: Path) -> list[Caption]:
    normalized = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n").strip()
    if not normalized:
        return []
    captions: list[Caption] = []
    for block_index, block in enumerate(re.split(r"\n\s*\n", normalized), start=1):
        lines = block.splitlines()
        if lines and lines[0].strip().isdigit():
            label = lines.pop(0).strip()
        else:
            label = str(block_index)
        if not lines:
            raise ValueError(f"caption {label}: missing time line")
        match = SRT_TIME.match(lines.pop(0).strip())
        if not match:
            raise ValueError(f"caption {label}: invalid SRT time line")
        groups = match.groupdict()
        captions.append(
            Caption(
                _ms(groups["sh"], groups["sm"], groups["ss"], groups["sms"]),
                _ms(groups["eh"], groups["em"], groups["es"], groups["ems"]),
                "\n".join(lines),
                label,
            )
        )
    return captions


def _as_number(value: Any, label: str) -> float:
    try:
        return float(value)
    except (TypeError, ValueError) as error:
        raise ValueError(f"{label}: expected a numeric timestamp") from error


def _json_time(item: dict[str, Any], ms_names: tuple[str, ...], sec_names: tuple[str, ...], label: str) -> int:
    for name in ms_names:
        if name in item:
            return round(_as_number(item[name], label))
    for name in sec_names:
        if name in item:
            return round(_as_number(item[name], label) * 1000)
    raise ValueError(f"{label}: missing timestamp ({'/'.join(ms_names)})")


def parse_json(path: Path) -> list[Caption]:
    payload = json.loads(path.read_text(encoding="utf-8-sig"))
    if isinstance(payload, dict):
        for key in ("captions", "segments", "items"):
            if isinstance(payload.get(key), list):
                payload = payload[key]
                break
    if not isinstance(payload, list):
        raise ValueError("JSON root must be a list or contain a captions/segments/items list")
    captions: list[Caption] = []
    for index, raw in enumerate(payload, start=1):
        if not isinstance(raw, dict):
            raise ValueError(f"caption {index}: expected an object")
        label = str(raw.get("id", index))
        text = raw.get("text", raw.get("content", ""))
        captions.append(
            Caption(
                _json_time(raw, ("startMs", "start_ms"), ("start", "startSeconds"), f"caption {label} start"),
                _json_time(raw, ("endMs", "end_ms"), ("end", "endSeconds"), f"caption {label} end"),
                str(text),
                label,
            )
        )
    return captions


def validate(captions: list[Caption], max_chars: int) -> list[str]:
    errors: list[str] = []
    previous: Caption | None = None
    for caption in captions:
        prefix = f"caption {caption.label}"
        if caption.end_ms <= caption.start_ms:
            errors.append(f"{prefix}: end ({caption.end_ms}) must be after start ({caption.start_ms})")
        if not caption.text.strip():
            errors.append(f"{prefix}: text is empty")
        if "\n" in caption.text or "\r" in caption.text:
            errors.append(f"{prefix}: caption must remain on one line")
        compact_length = len(re.sub(r"\s+", "", caption.text))
        if max_chars > 0 and compact_length > max_chars:
            errors.append(f"{prefix}: {compact_length} non-space characters exceeds --max-chars {max_chars}")
        if previous is not None:
            if caption.start_ms < previous.start_ms:
                errors.append(f"{prefix}: start time is earlier than caption {previous.label}")
            if caption.start_ms < previous.end_ms:
                errors.append(f"{prefix}: overlaps caption {previous.label} by {previous.end_ms - caption.start_ms} ms")
        previous = caption
    if not captions:
        errors.append("no captions found")
    return errors


def load(path: Path) -> list[Caption]:
    suffix = path.suffix.lower()
    if suffix == ".srt":
        return parse_srt(path)
    if suffix == ".json":
        return parse_json(path)
    raise ValueError("unsupported format; expected .json or .srt")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("captions", nargs="+", type=Path, help="Caption .json and/or .srt files")
    parser.add_argument("--max-chars", type=int, default=32, help="Maximum non-space characters per caption; 0 disables")
    parser.add_argument("--json", action="store_true", help="Emit a machine-readable report")
    args = parser.parse_args()

    reports: list[dict[str, Any]] = []
    failed = False
    for path in args.captions:
        if not path.is_file():
            reports.append({"path": str(path), "ok": False, "count": 0, "errors": ["file not found"]})
            failed = True
            continue
        try:
            captions = load(path)
            errors = validate(captions, args.max_chars)
        except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as error:
            captions = []
            errors = [str(error)]
        ok = not errors
        failed = failed or not ok
        reports.append({"path": str(path.resolve()), "ok": ok, "count": len(captions), "errors": errors})

    if args.json:
        print(json.dumps(reports, ensure_ascii=False, indent=2))
    else:
        for report in reports:
            status = "OK" if report["ok"] else "FAIL"
            print(f"[{status}] {report['path']} ({report['count']} captions)")
            for error in report["errors"]:
                print(f"  - {error}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
