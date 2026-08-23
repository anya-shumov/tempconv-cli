"""Command line interface for tempconv."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from tempconv.core import (
    TemperatureError,
    convert,
    convert_lines,
    format_temperature,
    parse_scale,
    parse_temperature,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tempconv",
        description="Convert Celsius, Fahrenheit, and Kelvin values.",
    )
    parser.add_argument("value", nargs="?", help="temperature such as 21C")
    parser.add_argument("-t", "--to", required=True, help="target scale: C, F, or K")
    parser.add_argument("-f", "--file", type=Path, help="read one temperature per line")
    parser.add_argument("-o", "--output", type=Path, help="write batch output to a file")
    parser.add_argument("-p", "--precision", type=int, default=1, help="digits after the decimal point")
    return parser


def _write_results(results: list[str], output: Path | None) -> None:
    payload = "\n".join(results)
    if output is None:
        print(payload)
        return
    output.write_text(payload + ("\n" if payload else ""), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        target = parse_scale(args.to)
        if args.precision < 0 or args.precision > 6:
            raise TemperatureError("precision must be between 0 and 6")
        if args.file is not None:
            if args.value is not None:
                raise TemperatureError("use either VALUE or --file, not both")
            text = args.file.read_text(encoding="utf-8")
            results = convert_lines(text.splitlines(), target, args.precision)
            _write_results(results, args.output)
            return 0
        if args.value is None:
            raise TemperatureError("missing temperature")
        value, scale = parse_temperature(args.value)
        converted = convert(value, scale, target)
        print(format_temperature(converted, target, args.precision))
        return 0
    except (TemperatureError, OSError) as exc:
        print(f"tempconv: {exc}", file=sys.stderr)
        return 2
