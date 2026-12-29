import argparse
import csv
import json
from pathlib import Path

LABELS = {
    "en": {
        "summary": "New / removed / changed rows", "added": "Added", "removed": "Removed",
        "changed": "Changed", "row": "Row", "headers": "Headers must be unique and nonempty",
        "columns": "Column changes", "missing_key": "Key column missing", "blank_key": "Blank key",
        "duplicate": "Duplicate key", "read": "Unable to compare", "empty": "Empty table",
        "width": "Row has more cells than the header", "dependency": "Excel support requires openpyxl",
        "format": "Supported formats are CSV, XLSX, and XLSM", "sheet": "Sheet not found",
    },
    "zh": {
        "summary": "新增 / 删除 / 修改行数", "added": "新增", "removed": "删除",
        "changed": "修改", "row": "行", "headers": "表头需要非空且唯一",
        "columns": "字段变化", "missing_key": "缺少编号列", "blank_key": "编号为空",
        "duplicate": "编号重复", "read": "无法比较", "empty": "空表",
        "width": "行内单元格数量超过表头", "dependency": "Excel 支持需要安装 openpyxl",
        "format": "支持 CSV、XLSX 和 XLSM", "sheet": "找不到工作表",
    },
}


def quote(value):
    return json.dumps(value, ensure_ascii=False)


def rows(path, sheet, labels):
    if path.suffix.lower() == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle, strict=True)
            while True:
                line = reader.line_num + 1
                row = next(reader, None)
                if row is None:
                    break
                yield line, row
    elif path.suffix.lower() in {".xlsx", ".xlsm"}:
        try:
            from openpyxl import load_workbook
        except ImportError as error:
            raise ValueError(labels["dependency"]) from error
        workbook = load_workbook(path, read_only=True, data_only=False, keep_links=False)
        try:
            if sheet and sheet not in workbook.sheetnames:
                raise ValueError(f"{labels['sheet']}: {sheet}")
            worksheet = workbook[sheet] if sheet else workbook.active
            for index, cells in enumerate(worksheet.iter_rows(values_only=True), 1):
                yield index, ["" if cell is None else str(cell) for cell in cells]
        finally:
            workbook.close()
    else:
        raise ValueError(labels["format"])


def read_table(path, key, sheet, labels):
    stream = rows(path, sheet, labels)
    try:
        header_row = next(stream, None)
        if not header_row:
            raise ValueError(labels["empty"])
        headers = [cell.strip() for cell in header_row[1]]
        while headers and not headers[-1]:
            headers.pop()
        if not headers or "" in headers or len(headers) != len(set(headers)):
            raise ValueError(labels["headers"])
        if key not in headers:
            raise ValueError(f"{labels['missing_key']}: {quote(key)}")
        key_index = headers.index(key)
        records = {}
        for line, cells in stream:
            if not any(cell.strip() for cell in cells):
                continue
            if any(cells[len(headers):]):
                raise ValueError(f"{labels['width']}: {labels['row']} {line}")
            fields = (cells + [""] * len(headers))[:len(headers)]
            identifier = fields[key_index].strip()
            if not identifier:
                raise ValueError(f"{labels['blank_key']}: {labels['row']} {line}")
            if identifier in records:
                raise ValueError(f"{labels['duplicate']} {quote(identifier)}: "
                                 f"{labels['row']} {records[identifier][0]}, {line}")
            records[identifier] = (line, dict(zip(headers, fields)))
        return headers, records
    except Exception as error:
        raise ValueError(f"{path}: {error}") from error
    finally:
        stream.close()


def compare(old, new, key, sheet, labels):
    old_headers, old_rows = read_table(old, key, sheet, labels)
    new_headers, new_rows = read_table(new, key, sheet, labels)
    added = new_rows.keys() - old_rows.keys()
    removed = old_rows.keys() - new_rows.keys()
    shared = [name for name in old_headers if name != key and name in new_headers]
    changed = []
    for identifier in sorted(old_rows.keys() & new_rows.keys()):
        old_line, before = old_rows[identifier]
        new_line, after = new_rows[identifier]
        diffs = [f"{quote(name)}: {quote(before[name])} → {quote(after[name])}"
                 for name in shared if before[name] != after[name]]
        if diffs:
            changed.append((identifier, old_line, new_line, diffs))
    print(f"{labels['summary']}: {len(added)} / {len(removed)} / {len(changed)}")
    for headers, other, kind in ((new_headers, old_headers, "added"), (old_headers, new_headers, "removed")):
        for name in headers:
            if name not in other:
                print(f"- {labels['columns']} · {labels[kind]}: {quote(name)}")
    for identifiers, records, kind in ((added, new_rows, "added"), (removed, old_rows, "removed")):
        for identifier in sorted(identifiers):
            print(f"- {labels[kind]} {quote(identifier)} · {labels['row']} {records[identifier][0]}")
    for identifier, old_line, new_line, diffs in changed:
        print(f"- {labels['changed']} {quote(identifier)} · {labels['row']} {old_line} → {new_line}")
        for diff in diffs:
            print(f"  - {diff}")


def main():
    parser = argparse.ArgumentParser(description="Compare two tables by key / 按编号对比表格")
    parser.add_argument("old", type=Path)
    parser.add_argument("new", type=Path)
    parser.add_argument("--key", required=True)
    parser.add_argument("--sheet")
    parser.add_argument("--lang", choices=LABELS, default="en")
    args = parser.parse_args()
    labels = LABELS[args.lang]
    try:
        compare(args.old, args.new, args.key, args.sheet, labels)
    except ValueError as error:
        print(f"{labels['read']}: {error}")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
