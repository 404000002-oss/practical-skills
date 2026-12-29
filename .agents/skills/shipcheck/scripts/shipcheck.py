import argparse
import os
import re
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit
from zipfile import BadZipFile, ZipFile

LINK = re.compile(r"!?\[[^\]\n]*\]\(\s*(?:<([^>\n]+)>|([^\s)]+))")
MAX_MARKDOWN = 2 * 1024 * 1024
MESSAGES = {
    "en": ("Files checked", "Missing required path", "Broken local link", "Review bundled path",
           "Markdown skipped", "No findings in the checked scope", "Unable to read input"),
    "zh": ("已检查文件", "缺少必需路径", "本地链接失效", "请核对误打包路径",
           "已跳过 Markdown", "检查范围内未发现问题", "无法读取输入"),
}


def risky(path):
    parts = PurePosixPath(path.lower()).parts
    name = parts[-1]
    private_env = name == ".env" or (name.startswith(".env.") and name not in
                                      {".env.example", ".env.sample", ".env.template"})
    return private_env or name.endswith((".pem", ".key", ".pfx")) or any(
        part in {".git", "node_modules", "__pycache__", ".venv"} for part in parts)


def inventory(source):
    if source.is_dir():
        files = {}
        for parent_name, dirs, names in os.walk(source):
            parent = Path(parent_name)
            dirs[:] = [name for name in dirs if not (parent / name).is_symlink()]
            for name in names:
                item = parent / name
                if item.is_file() and not item.is_symlink():
                    files[item.relative_to(source).as_posix()] = item
        return None, files
    archive = ZipFile(source)
    return archive, {member.filename: member for member in archive.infolist() if not member.is_dir()}


def read_markdown(archive, item):
    size = item.file_size if archive else item.stat().st_size
    if size > MAX_MARKDOWN:
        return None
    handle = archive.open(item) if archive else item.open("rb")
    with handle:
        return handle.read(MAX_MARKDOWN + 1).decode("utf-8-sig", errors="replace")


def check(source, required, labels):
    checked, missing, broken, flagged, skipped, clean, _ = labels
    archive, files = inventory(source)
    try:
        names = set(files)
        directories = {parent.as_posix() for name in names for parent in PurePosixPath(name).parents}
        known = names | directories
        first = {name.partition("/")[0] for name in names}
        wrapper = next(iter(first)) + "/" if len(first) == 1 and all("/" in name for name in names) else ""
        findings = []
        for name in required:
            target = name.replace("\\", "/").removesuffix("/")
            if target not in known and wrapper + target not in known:
                findings.append((True, missing, name))

        for name, item in sorted(files.items()):
            if risky(name):
                findings.append((False, flagged, name))
            elif name.lower().endswith((".md", ".markdown")):
                try:
                    text = read_markdown(archive, item)
                except (OSError, RuntimeError, BadZipFile, NotImplementedError):
                    text = None
                if text is None:
                    findings.append((False, skipped, name))
                    continue
                fenced = False
                for line_number, line in enumerate(text.splitlines(), 1):
                    if line.lstrip().startswith(("```", "~~~")):
                        fenced = not fenced
                        continue
                    if fenced:
                        continue
                    for match in LINK.finditer(line):
                        raw = match.group(1) or match.group(2)
                        if raw.startswith(("#", "//")) or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", raw):
                            if re.match(r"^[A-Za-z]:[\\/]", raw):
                                findings.append((True, broken, f"{name}:{line_number} → {raw}"))
                            continue
                        target = unquote(urlsplit(raw).path)
                        parent = PurePosixPath(name).parent.as_posix()
                        base = wrapper if target.startswith("/") else parent + "/"
                        pieces = []
                        for part in (base + target.lstrip("/")).split("/"):
                            if part == ".." and pieces and pieces[-1] != "..":
                                pieces.pop()
                            elif part not in {"", "."}:
                                pieces.append(part)
                        if target and "/".join(pieces) not in known:
                            findings.append((True, broken, f"{name}:{line_number} → {raw}"))
        print(f"{checked}: {len(files)}")
        for _, label, detail in findings:
            print(f"- {label}: {detail}")
        if not findings:
            print(clean)
        return 1 if any(block for block, _, _ in findings) else 0
    finally:
        if archive:
            archive.close()


def main():
    parser = argparse.ArgumentParser(description="Inspect a delivery ZIP or folder / 检查交付包")
    parser.add_argument("source", type=Path)
    parser.add_argument("--require", action="append", default=[])
    parser.add_argument("--lang", choices=MESSAGES, default="en")
    args = parser.parse_args()
    try:
        return check(args.source, args.require, MESSAGES[args.lang])
    except (OSError, BadZipFile, ValueError) as error:
        print(f"{MESSAGES[args.lang][-1]}: {error}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
