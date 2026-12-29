import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import gettempdir

VERSION = re.compile(r"v?(\d+(?:\.\d+){0,2})")
LABELS = {
    "en": {
        "project": "Project", "missing": "not found on PATH", "other": "Other PATH entry",
        "skipped": "project-local executable, version check skipped", "unknown": "version unavailable",
        "declared": "Repository requirement", "lock": "Lockfiles", "none": "none found",
        "mismatch": "Version mismatch", "match": "Version matches", "multiple": "Multiple lockfiles found",
        "bad_path": "Project folder not found", "bad_config": "Could not read project declaration",
    },
    "zh": {
        "project": "项目", "missing": "PATH 中未找到", "other": "其他 PATH 候选",
        "skipped": "项目目录内的可执行文件，已跳过版本探测", "unknown": "无法检测版本",
        "declared": "仓库版本声明", "lock": "锁文件", "none": "未找到",
        "mismatch": "版本不匹配", "match": "版本匹配", "multiple": "发现多个锁文件，请确认使用哪个包管理器",
        "bad_path": "找不到项目目录", "bad_config": "无法读取项目声明",
    },
}

TOOLS = {
    "node": ["--version"],
    "npm": ["--version"],
    "python": ["-I", "-S", "--version"],
    "git": ["--version"],
}


def tool_paths(name):
    paths = []
    seen = set()
    for directory in filter(None, os.get_exec_path()):
        location = Path(directory.strip('"'))
        if not location.is_absolute():
            continue
        result = shutil.which(name, path=str(location))
        if result:
            spelling = os.path.normcase(os.path.abspath(result))
            if spelling not in seen:
                seen.add(spelling)
                paths.append(spelling)
    return paths


def version_for(path, arguments, project, labels):
    if Path(path).resolve().is_relative_to(project):
        return labels["skipped"], None
    environment = os.environ.copy()
    for variable in ("NODE_OPTIONS", "NODE_PATH", "PYTHONPATH", "PYTHONHOME"):
        environment.pop(variable, None)
    try:
        run = subprocess.run([path, *arguments], capture_output=True, text=True, timeout=4,
                             cwd=gettempdir(), env=environment, errors="replace", check=False)
    except (OSError, subprocess.TimeoutExpired):
        return labels["unknown"], None
    version = VERSION.search(run.stdout + run.stderr) if run.returncode == 0 else None
    if not version:
        return labels["unknown"], None
    return version.group(1), version.group(1)


def declared(project):
    for filename, tool in ((".node-version", "node"), (".nvmrc", "node"), (".python-version", "python")):
        file = project / filename
        if file.is_file():
            with file.open(encoding="utf-8-sig") as handle:
                yield filename, tool, handle.readline(1000).strip()
    package = project / "package.json"
    if package.is_file():
        content = json.loads(package.read_text(encoding="utf-8-sig"))
        if not isinstance(content, dict):
            raise ValueError("package.json")
        engines = content.get("engines")
        if isinstance(engines, dict):
            for tool in ("node", "npm"):
                if isinstance(engines.get(tool), str):
                    yield f"package.json engines.{tool}", tool, engines[tool]
        if isinstance(content.get("packageManager"), str):
            yield "package.json packageManager", "package manager", content["packageManager"]
    pyproject = project / "pyproject.toml"
    if pyproject.is_file():
        try:
            import tomllib
        except ImportError:
            return
        with pyproject.open("rb") as handle:
            settings = tomllib.load(handle).get("project", {})
        if isinstance(settings, dict) and isinstance(settings.get("requires-python"), str):
            yield "pyproject.toml requires-python", "python", settings["requires-python"]


def diagnose(project, labels):
    print(f"{labels['project']}: {project}")
    active = {}
    for name, args in TOOLS.items():
        paths = tool_paths(name)
        if not paths:
            print(f"- {name}: {labels['missing']}")
            continue
        message, version = version_for(paths[0], args, project, labels)
        active[name] = version
        print(f"- {name}: {message} · {paths[0]}")
        for path in paths[1:]:
            print(f"  - {labels['other']}: {path}")

    try:
        for origin, name, requirement in declared(project):
            print(f"- {labels['declared']}: {origin} · {requirement}")
            explicit = VERSION.fullmatch(requirement)
            if explicit and active.get(name):
                expected = explicit.group(1).split(".")
                actual = active[name].split(".")[:len(expected)]
                result = "match" if expected == actual else "mismatch"
                print(f"  - {labels[result]}: {name} {active[name]} / {requirement}")
    except (OSError, ValueError) as error:
        print(f"- {labels['bad_config']}: {error}")
    lockfiles = [name for name in ("package-lock.json", "npm-shrinkwrap.json", "pnpm-lock.yaml",
                                   "yarn.lock", "bun.lock", "bun.lockb", "uv.lock", "poetry.lock",
                                   "Pipfile.lock") if (project / name).is_file()]
    print(f"- {labels['lock']}: {', '.join(lockfiles) or labels['none']}")
    node_locks = {"package-lock.json", "npm-shrinkwrap.json", "pnpm-lock.yaml", "yarn.lock", "bun.lock", "bun.lockb"}
    if len(set(lockfiles) & node_locks) > 1:
        print(f"- {labels['multiple']}")


def main():
    parser = argparse.ArgumentParser(description="Diagnose project runtimes / 诊断项目运行环境")
    parser.add_argument("project", type=Path)
    parser.add_argument("--lang", choices=LABELS, default="en")
    args = parser.parse_args()
    labels = LABELS[args.lang]
    project = args.project.resolve()
    if not project.is_dir():
        print(f"{labels['bad_path']}: {project}")
        return 2
    diagnose(project, labels)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
