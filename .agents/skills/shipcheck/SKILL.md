---
name: shipcheck
description: Inspect a delivery ZIP or project folder for missing required files, broken local Markdown links, and accidentally bundled development files before shipment. 支持中文交付检查。
---

# ShipCheck · 交付包检查

Run `python scripts/shipcheck.py <zip-or-folder> --lang zh` from this skill folder, or choose `--lang en` for English. Supply `--require` once per file or directory the intended recipient needs. When given a ZIP with a wrapper folder, required paths may be relative to that folder.

Report blockers with their locations. Distinguish missing deliverables, broken internal references, and sensitive-looking filenames. The script reads filenames only for sensitive entries, ignores remote links, and never extracts ZIPs. If an artifact is missing, identify the dependency before asking the user whether to rebuild or repackage.

中文版交接报告按文件列出缺项、坏引用和误打包项。外链与整包运行结果需要单独验证。
