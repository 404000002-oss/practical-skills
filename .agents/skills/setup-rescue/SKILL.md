---
name: setup-rescue
description: Diagnose why a Node or Python project fails to start by checking runtime versions, competing PATH entries, and repository declarations. 支持中文环境诊断。
---

# Setup Rescue · 启动环境诊断

Run `python scripts/setup_rescue.py PROJECT --lang zh` from this skill folder, or use `--lang en`. The diagnostic inventories Node, npm, Python, and Git, compares exact version pins where possible, and lists project package-manager evidence. It does not install packages or run project startup scripts.

Compare against the first error from the user's original command. If multiple executable paths appear, identify which one the user's shell actually invoked. A resolved project-local executable is listed but not run by the diagnostic. Determine the smallest repair and retry the original command after any authorized changes.

中文报告应指出实际命令路径、版本声明以及证据不足的地方。只有原命令成功才算修复完成。
