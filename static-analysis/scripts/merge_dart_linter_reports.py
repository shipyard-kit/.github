#!/usr/bin/env python3
"""Validate and merge dart_code_linter 4.4.5 JSON reports."""
import argparse
import json
from pathlib import Path


def read_report(path: Path, field: str, *, allow_empty: bool = False) -> dict:
    raw = path.read_text(encoding="utf-8").strip()
    # The 4.4.5 unused-files JSON reporter emits no output when there are no
    # records. This is accepted only after the CLI itself exited successfully.
    if not raw and allow_empty:
        return {field: []}
    try:
        report = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: invalid {field} JSON") from exc
    if not isinstance(report, dict) or report.get("formatVersion") != 2 or not isinstance(report.get(field), list):
        raise ValueError(f"{path}: unexpected {field} report schema")
    return report


def merge(analyze: Path, unused: Path, prefix: str) -> dict:
    a = read_report(analyze, "records")
    u = read_report(unused, "unusedFiles", allow_empty=True)
    pref = prefix.replace("\\", "/").strip("/")
    pref = "" if pref == "." else pref
    def normalize(record):
        if not isinstance(record, dict) or not isinstance(record.get("path"), str) or not record["path"]:
            raise ValueError("report record missing path")
        result = dict(record)
        path = result["path"].replace("\\", "/")
        while path.startswith("./"):
            path = path[2:]
        result["path"] = f"{pref}/{path}" if pref else path
        return result
    return {"formatVersion": 2, "records": [normalize(r) for r in a["records"]],
            "unusedFiles": [normalize(r) for r in u["unusedFiles"]]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("analyze", type=Path)
    parser.add_argument("unused", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--prefix", default=".")
    args = parser.parse_args()
    args.output.write_text(json.dumps(merge(args.analyze, args.unused, args.prefix), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
