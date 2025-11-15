from __future__ import annotations

import argparse
from pathlib import Path

from .validation import sort_mmsi_records


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="mmsi_validator",
        description="Validasi dan sortir MMSI AIS sesuai aturan Indonesia.",
    )
    parser.add_argument(
        "--input",
        "-i",
        type=Path,
        default=Path("AIS_2023_01_01.csv"),
        help="Path file CSV AIS yang akan divalidasi (default: AIS_2023_01_01.csv).",
    )
    parser.add_argument(
        "--output-dir",
        "-o",
        type=Path,
        default=None,
        help="Folder tujuan hasil sortir (default: subfolder outputs di lokasi file input).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    csv_path = args.input
    if not csv_path.exists():
        parser.error(f"tidak menemukan file {csv_path}")

    summary_path = sort_mmsi_records(csv_path, args.output_dir)
    print(summary_path.read_text(encoding="utf-8"), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
