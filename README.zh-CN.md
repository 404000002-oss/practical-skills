# Practical Skills · 三个日常实用技能

[English](README.md)

三个技能可分别安装，检测脚本在本机运行，支持中文和英文报告。

| 技能 | 什么时候用 |
| --- | --- |
| [ShipCheck · 交付包检查](.agents/skills/shipcheck/SKILL.md) | 发送 ZIP 或项目文件夹之前，检查有没有漏发文件、坏链接或可能误打包的本地文件。 |
| [SheetReceipt · 表格差异单](.agents/skills/sheet-receipt/SKILL.md) | 按订单号、SKU 或其他唯一编号对齐两份 CSV 或 Excel，找出新增、删除和变更字段，附上源行号。 |
| [Setup Rescue · 启动环境诊断](.agents/skills/setup-rescue/SKILL.md) | 项目在别处能跑、本机启动报错时，找出实际调用的 Node、Python、npm 和 Git，核对项目的版本声明。 |

## 在 Codex 或 Antigravity 中使用

打开这个仓库作为工作区，也可以把需要的技能文件夹复制到已有项目的 `.agents/skills/` 下。复制时保留整个技能目录。

- 「用 ShipCheck 检查这份发布 ZIP，确认有 `index.html` 和 `README.md`，给我中文报告。」
- 「用 SheetReceipt 按订单编号比较两张表，给出原始行号，方便我复核。」
- 「用 Setup Rescue 看项目为什么启动失败，先告诉我查到了什么。」

## 直接运行中文版

在仓库根目录运行。需要 Python 3.11 或更新版本。Windows 上也可以把 `python` 换成 `py -3`。要改用英文，将 `--lang zh` 换成 `--lang en`。

```sh
python -X utf8 .agents/skills/shipcheck/scripts/shipcheck.py examples/delivery --require missing.pdf --lang zh
python -X utf8 .agents/skills/sheet-receipt/scripts/sheet_receipt.py examples/orders-before.csv examples/orders-after.csv --key id --lang zh
python -X utf8 .agents/skills/setup-rescue/scripts/setup_rescue.py examples/environment --lang zh
```

- **ShipCheck** 的演示故意缺少文件。脚本检查 Markdown 内联本地链接、指定必需文件和常见的误打包路径。缺文件或存在坏链接时退出码为 1；可疑文件名会单独列出供复核。读取 ZIP 时无需解压。
- **SheetReceipt** 直接支持 UTF-8 CSV。要读 Excel，可运行 `python -m pip install openpyxl`。默认读取活动工作表，也可以用 `--sheet 工作表名`。Excel 按公式文本比较，编号为空或重复时会停止并说明行号。
- **Setup Rescue** 列出版本证据和可执行路径，检查明确的版本固定值。遇到版本范围会列出供复核。它只读配置，不安装依赖、也不运行项目启动脚本。

[MIT 许可证](LICENSE)
