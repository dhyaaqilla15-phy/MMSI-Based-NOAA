from __future__ import annotations

import csv
from pathlib import Path
from typing import Dict, Iterable, Iterator, Optional, Tuple


VALID_MID_MIN = 201
VALID_MID_MAX = 775


def _mid_ok(value: int) -> bool:
    return VALID_MID_MIN <= value <= VALID_MID_MAX


def validate_mmsi(mmsi_raw: str) -> Tuple[bool, str]:
    if mmsi_raw is None:
        return False, "missing"

    mmsi_str = str(mmsi_raw).strip()
    if not mmsi_str:
        return False, "empty"
    if len(mmsi_str) != 9:
        return False, "length not 9"
    if not mmsi_str.isdigit():
        return False, "non-digit characters"

    prefix = mmsi_str[0]

    if prefix in "234567":
        mid = int(mmsi_str[:3])
        ok = _mid_ok(mid)
        return ok, "" if ok else "MID out of range"

    if prefix == "8":
        mid = int(mmsi_str[1:4])
        ok = _mid_ok(mid)
        return ok, "" if ok else "handheld MID out of range"

    if prefix == "9":
        if mmsi_str.startswith(("970", "972", "974")):
            return True, ""
        if mmsi_str.startswith(("98", "99")):
            mid = int(mmsi_str[2:5])
            ok = _mid_ok(mid)
            return ok, "" if ok else "auxiliary MID out of range"
        return False, "invalid prefix 9 pattern"

    if prefix == "0":
        if mmsi_str.startswith("00"):
            mid = int(mmsi_str[2:5])
            ok = _mid_ok(mid)
            return ok, "" if ok else "coast MID out of range"
        mid = int(mmsi_str[1:4])
        ok = _mid_ok(mid)
        return ok, "" if ok else "group MID out of range"

    return False, "invalid starting digit"


def _prepare_row(row: Dict[str, str], valid: bool, reason: str) -> Dict[str, str]:
    row = dict(row)
    row["is_valid_mmsi"] = "True" if valid else "False"
    row["mmsi_validation_reason"] = reason
    return row


def sort_mmsi_records(
    csv_path: Path,
    outputs_dir: Optional[Path] = None,
) -> Path:
    if outputs_dir is None:
        outputs_dir = csv_path.parent / "outputs"
    outputs_dir.mkdir(parents=True, exist_ok=True)

    valid_path = outputs_dir / f"{csv_path.stem}_valid.csv"
    invalid_path = outputs_dir / f"{csv_path.stem}_invalid.csv"
    summary_path = outputs_dir / f"{csv_path.stem}_mmsi_summary.txt"

    total_count = 0
    valid_count = 0

    with csv_path.open(newline="", encoding="utf-8") as source, \
            valid_path.open("w", newline="", encoding="utf-8") as valid_file, \
            invalid_path.open("w", newline="", encoding="utf-8") as invalid_file:

        reader = csv.DictReader(source)
        if reader.fieldnames is None:
            raise ValueError("CSV must have a header row")

        fieldnames = list(reader.fieldnames) + ["is_valid_mmsi", "mmsi_validation_reason"]

        valid_writer = csv.DictWriter(valid_file, fieldnames=fieldnames)
        invalid_writer = csv.DictWriter(invalid_file, fieldnames=fieldnames)
        valid_writer.writeheader()
        invalid_writer.writeheader()

        for row in reader:
            total_count += 1
            valid, reason = validate_mmsi(row.get("MMSI", ""))
            prepared = _prepare_row(row, valid, reason)
            if valid:
                valid_count += 1
                valid_writer.writerow(prepared)
            else:
                invalid_writer.writerow(prepared)

    invalid_count = total_count - valid_count
    valid_ratio = (valid_count / total_count * 100) if total_count else 0.0
    summary_text = (
        f"Input file: {csv_path.name}\n"
        f"Total records: {total_count}\n"
        f"Valid MMSI: {valid_count}\n"
        f"Invalid MMSI: {invalid_count}\n"
        f"Valid percentage: {valid_ratio:.2f}%\n"
    )
    summary_path.write_text(summary_text, encoding="utf-8")
    return summary_path


def validate_rows(rows: Iterable[Dict[str, str]]) -> Iterator[Dict[str, str]]:
    for row in rows:
        valid, reason = validate_mmsi(row.get("MMSI", ""))
        yield _prepare_row(row, valid, reason)
