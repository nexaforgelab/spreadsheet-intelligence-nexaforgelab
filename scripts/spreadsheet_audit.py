#!/usr/bin/env python3
"""Audit CSV/XLSX spreadsheets for commercial delivery readiness."""

from __future__ import annotations

import argparse
import csv
import json
import re
import tempfile
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


NS = {
    "main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "rel": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}


def audit_csv(path: Path) -> dict:
    rows = []
    with path.open(newline="", encoding="utf-8-sig") as fh:
        reader = csv.reader(fh)
        for idx, row in enumerate(reader):
            rows.append(row)
            if idx >= 1000:
                break
    widths = [len(row) for row in rows]
    headers = rows[0] if rows else []
    duplicate_headers = sorted({h for h in headers if h and headers.count(h) > 1})
    blank_rows = sum(1 for row in rows if not any(cell.strip() for cell in row))
    return {
        "format": "csv",
        "sample_rows": len(rows),
        "columns": max(widths) if widths else 0,
        "headers": headers,
        "duplicate_headers": duplicate_headers,
        "blank_rows_in_sample": blank_rows,
        "risks": ["duplicate headers"] if duplicate_headers else [],
    }


def audit_xlsx(path: Path) -> dict:
    with zipfile.ZipFile(path) as zf:
        names = zf.namelist()
        workbook_xml = zf.read("xl/workbook.xml") if "xl/workbook.xml" in names else b""
        sheets = []
        if workbook_xml:
            root = ET.fromstring(workbook_xml)
            for sheet in root.findall(".//main:sheet", NS):
                sheets.append({
                    "name": sheet.attrib.get("name"),
                    "sheetId": sheet.attrib.get("sheetId"),
                    "state": sheet.attrib.get("state", "visible"),
                })
        sheet_files = [n for n in names if re.match(r"xl/worksheets/sheet\d+\.xml$", n)]
        formulas = 0
        dimensions = []
        for name in sheet_files:
            xml = zf.read(name)
            formulas += len(re.findall(rb"<f[ >]", xml))
            m = re.search(rb'<dimension ref="([^"]+)"', xml)
            dimensions.append({"file": name, "dimension": m.group(1).decode() if m else None})
        return {
            "format": "xlsx",
            "valid_zip": True,
            "sheet_count": len(sheets) or len(sheet_files),
            "sheets": sheets,
            "worksheet_files": sheet_files,
            "dimensions": dimensions,
            "formula_count": formulas,
            "shared_strings": "xl/sharedStrings.xml" in names,
            "charts": len([n for n in names if n.startswith("xl/charts/")]),
            "external_links": len([n for n in names if n.startswith("xl/externalLinks/")]),
            "risks": ["external links present"] if any(n.startswith("xl/externalLinks/") for n in names) else [],
        }


def audit(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(path)
    suffix = path.suffix.lower()
    detail = audit_csv(path) if suffix in {".csv", ".tsv"} else audit_xlsx(path)
    return {
        "brand": "NexaForgeLab",
        "homepage": "https://www.deeplab.im/",
        "path": str(path),
        "size_bytes": path.stat().st_size,
        "detail": detail,
        "commercial_checks": [
            "save processed workbook as a copy",
            "validate row and column counts before and after edits",
            "verify formulas, charts, hidden sheets, and external links",
            "render charts with cross-platform fonts when exporting images",
        ],
    }


def self_test() -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "sample.csv"
        path.write_text("name,amount\nA,10\nB,20\n", encoding="utf-8")
        report = audit(path)
        passed = report["detail"]["columns"] == 2 and report["detail"]["sample_rows"] == 3
        return {"passed": passed, "report": report}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("spreadsheet", nargs="?")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    result = self_test() if args.self_test else audit(Path(args.spreadsheet).expanduser())
    payload = json.dumps(result, ensure_ascii=False, indent=2)
    if args.out:
        args.out.write_text(payload + "\n", encoding="utf-8")
    print(payload)
    return 0 if result.get("passed", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())

