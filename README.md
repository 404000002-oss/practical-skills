# Practical Skills

[简体中文](README.zh-CN.md)

Three independent Agent Skills with local command-line tools. Prompts and reports can be in English or Chinese. The tools leave input files in place.

| Skill | What you can do with it |
| --- | --- |
| [ShipCheck](.agents/skills/shipcheck/SKILL.md) | Before sending a ZIP or folder, check required files, local Markdown links, and filenames that deserve a second look. |
| [SheetReceipt](.agents/skills/sheet-receipt/SKILL.md) | Compare two CSV or Excel tables by order ID, SKU, or another unique key. See which rows changed and where to find them. |
| [Setup Rescue](.agents/skills/setup-rescue/SKILL.md) | Diagnose a Node or Python setup by checking executable paths, detected versions, and repository version declarations. |

## Use in Codex or Antigravity

Open the repository as a workspace, or copy an individual folder from `.agents/skills/` into that location in your project. Each folder contains its own instructions and tool.

- “Use ShipCheck on my release ZIP. Require `index.html` and `README.md`. Tell me what blocks delivery.”
- “Use SheetReceipt to compare these two tables on `id`. Show the source row for each change.”
- “Use Setup Rescue to investigate why this project starts on one computer but fails here.”

## Try the tools directly

Run these from the repository root with Python 3.11 or newer. On Windows, `py -3` can replace `python`. Use `--lang zh` for Chinese.

```sh
python -X utf8 .agents/skills/shipcheck/scripts/shipcheck.py examples/delivery --require missing.pdf --lang en
python -X utf8 .agents/skills/sheet-receipt/scripts/sheet_receipt.py examples/orders-before.csv examples/orders-after.csv --key id --lang en
python -X utf8 .agents/skills/setup-rescue/scripts/setup_rescue.py examples/environment --lang en
```

The delivery fixture intentionally fails. ShipCheck checks local inline Markdown links, listed deliverables, and a short list of filenames. It returns exit code 1 for a missing required path or broken link, and lists suspicious filenames for review. It can inspect ZIP contents without extracting them.

SheetReceipt compares UTF-8 CSV with no add-on. Enable Excel support with `python -m pip install openpyxl`. For Excel it defaults to the active worksheet, or use `--sheet NAME`. Formula strings are compared directly. Blank or duplicate keys stop the comparison.

Setup Rescue reports PATH candidates, version information it can obtain, and matching exact version pins. It reports version ranges for review. Use the original failing command to confirm a repair.

[MIT License](LICENSE)
