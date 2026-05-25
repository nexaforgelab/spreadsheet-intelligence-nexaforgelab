#!/usr/bin/env python3
"""Commercial CSV workbench: select, filter, sort, group-sum, and profile."""

from __future__ import annotations

import argparse
import csv
import json
import statistics
import tempfile
from collections import defaultdict
from pathlib import Path


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def write_rows(path: Path, rows: list[dict[str, object]], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def parse_filter(expr: str | None):
    if not expr:
        return lambda row: True
    if "==" in expr:
        key, value = expr.split("==", 1)
        return lambda row: row.get(key.strip(), "") == value.strip()
    if "!=" in expr:
        key, value = expr.split("!=", 1)
        return lambda row: row.get(key.strip(), "") != value.strip()
    if "contains" in expr:
        key, value = expr.split("contains", 1)
        return lambda row: value.strip().lower() in row.get(key.strip(), "").lower()
    raise ValueError("filter supports ==, !=, or contains")


def transform(input_path: Path, output_path: Path, select: list[str] | None, where: str | None, sort_by: str | None, group_by: str | None, sum_field: str | None) -> dict:
    if input_path.resolve() == output_path.resolve():
        raise ValueError("refusing to overwrite source CSV")
    rows = [row for row in read_rows(input_path) if parse_filter(where)(row)]
    if group_by and sum_field:
        grouped = defaultdict(float)
        for row in rows:
            try:
                grouped[row.get(group_by, "")] += float(row.get(sum_field, 0) or 0)
            except ValueError:
                pass
        rows = [{group_by: key, f"sum_{sum_field}": round(value, 6)} for key, value in grouped.items()]
        fields = [group_by, f"sum_{sum_field}"]
    else:
        if sort_by:
            rows.sort(key=lambda row: row.get(sort_by, ""))
        fields = select or (list(rows[0].keys()) if rows else [])
        rows = [{field: row.get(field, "") for field in fields} for row in rows]
    write_rows(output_path, rows, fields)
    return {
        "brand": "NexaForgeLab",
        "homepage": "https://www.deeplab.im/",
        "input": str(input_path),
        "output": str(output_path),
        "rows_written": len(rows),
        "fields": fields,
        "source_not_overwritten": input_path.resolve() != output_path.resolve(),
    }


def profile(path: Path) -> dict:
    rows = read_rows(path)
    fields = list(rows[0].keys()) if rows else []
    columns = {}
    for field in fields:
        values = [row.get(field, "") for row in rows]
        numeric = []
        for value in values:
            try:
                numeric.append(float(value))
            except ValueError:
                pass
        columns[field] = {
            "non_empty": sum(1 for value in values if value),
            "unique": len(set(values)),
            "numeric_count": len(numeric),
            "min": min(numeric) if numeric else None,
            "max": max(numeric) if numeric else None,
            "mean": statistics.mean(numeric) if numeric else None,
        }
    return {"rows": len(rows), "fields": fields, "columns": columns}


def self_test() -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "in.csv"
        out = Path(tmp) / "out.csv"
        src.write_text("cat,amount\nA,1\nA,2\nB,5\n", encoding="utf-8")
        report = transform(src, out, None, None, None, "cat", "amount")
        prof = profile(out)
        return {"passed": report["rows_written"] == 2 and prof["rows"] == 2, "report": report, "profile": prof}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", nargs="?")
    parser.add_argument("output", nargs="?")
    parser.add_argument("--select", nargs="*")
    parser.add_argument("--where")
    parser.add_argument("--sort-by")
    parser.add_argument("--group-by")
    parser.add_argument("--sum-field")
    parser.add_argument("--profile-only", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        data = self_test()
    elif args.profile_only:
        data = profile(Path(args.input))
    else:
        data = transform(Path(args.input), Path(args.output), args.select, args.where, args.sort_by, args.group_by, args.sum_field)
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0 if data.get("passed", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())

