---
name: sheet-receipt
description: Compare two CSV or Excel tables by a stable business identifier and prepare a row-level change receipt with source row numbers. 支持中文表格差异报告。
---

# SheetReceipt · 表格差异单

Identify the unique ID column with the user or table context. Run `python scripts/sheet_receipt.py OLD NEW --key COLUMN --lang zh` from this skill folder, or use `--lang en`. For Excel, install the optional `openpyxl` dependency in the intended Python environment. Use `--sheet` to choose the same sheet by name in both workbooks.

Use the reported before/after row numbers to explain changes. If a key is blank or duplicated, resolve the matching ambiguity before interpreting differences. The first row is the header. CSV input is UTF-8. Excel formulas are compared as expressions. If asked for the numeric effect of a formula, establish trustworthy recalculated values first.

中文输出可简报新增、删除和字段变化。以源文件行号为复核依据。
