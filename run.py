"""Unified entry point: run Pytest, then build an Allure HTML report.

The default report is a single self-contained index.html that can be opened
directly from Explorer. Pass --multi-file for the traditional static site.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from common.paths import (
    ALLURE_REPORT_DIR,
    ALLURE_RESULTS_DIR,
    PROJECT_ROOT,
    ensure_runtime_directories,
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="执行 UI 自动化测试，并在测试后生成 Allure HTML 报告。",
    )
    parser.add_argument(
        "paths",
        nargs="*",
        metavar="PATH",
        help="要执行的测试路径（相对项目根目录），默认执行 testcases。",
    )
    parser.add_argument("-k", dest="keyword", help="只执行名称匹配表达式的测试，原样传给 Pytest。")
    parser.add_argument("-m", dest="markexpr", help="只执行匹配标记表达式的测试，原样传给 Pytest。")
    parser.add_argument(
        "--no-report",
        action="store_true",
        help="保留 Allure 原始结果，但不调用 Allure CLI 生成 HTML。",
    )
    parser.add_argument(
        "--multi-file",
        action="store_true",
        help="生成传统多文件 Allure 报告（需通过 HTTP 服务访问）；默认生成可直接打开的单文件报告。",
    )
    return parser.parse_args(argv)


def _reset_directory(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True, exist_ok=True)


def build_pytest_command(args: argparse.Namespace) -> list[str]:
    command = [
        sys.executable,
        "-m",
        "pytest",
        "-v",
        f"--alluredir={ALLURE_RESULTS_DIR}",
    ]
    if args.keyword:
        command.extend(["-k", args.keyword])
    if args.markexpr:
        command.extend(["-m", args.markexpr])
    command.extend(args.paths or ["testcases"])
    return command


def find_allure() -> str | None:
    """Prefer PATH, then an optional Allure release unpacked under .tools."""
    executable = shutil.which("allure")
    if executable is not None:
        return executable

    tools_dir = PROJECT_ROOT / ".tools"
    if not tools_dir.is_dir():
        return None
    for installation in sorted(tools_dir.glob("allure-*"), reverse=True):
        bin_dir = installation / "bin"
        for filename in ("allure.bat", "allure.cmd", "allure"):
            candidate = bin_dir / filename
            if candidate.is_file():
                return str(candidate)
    return None


def generate_allure_report(*, single_file: bool = True) -> bool:
    """Build the HTML report and return whether Allure succeeded."""
    executable = find_allure()
    if executable is None:
        print(
            "[错误] 未找到 Allure CLI，测试结果已保留在 "
            f"{ALLURE_RESULTS_DIR}，但无法生成 HTML。\n"
            "请安装 Allure Commandline（需要 Java），确保 `allure --version` 可执行；"
            "也可以把官方发布包解压到项目的 .tools/allure-<版本>/ 目录。"
            "安装后可在已有结果上运行：\n"
            f'  allure generate "{ALLURE_RESULTS_DIR}" -o "{ALLURE_REPORT_DIR}" --single-file --clean',
            file=sys.stderr,
        )
        return False

    command = [
        executable,
        "generate",
        str(ALLURE_RESULTS_DIR),
        "-o",
        str(ALLURE_REPORT_DIR),
        "--clean",
    ]
    if single_file:
        command.append("--single-file")
    try:
        completed = subprocess.run(
            command,
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
    except OSError as exc:
        print(f"[错误] 无法启动 Allure CLI：{exc}", file=sys.stderr)
        return False

    if completed.returncode != 0:
        print(f"[错误] Allure 报告生成失败，退出码：{completed.returncode}", file=sys.stderr)
        if completed.stdout.strip():
            print(completed.stdout.strip(), file=sys.stderr)
        if completed.stderr.strip():
            print(completed.stderr.strip(), file=sys.stderr)
        return False
    return True


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    ensure_runtime_directories()

    try:
        _reset_directory(ALLURE_RESULTS_DIR)
        _reset_directory(ALLURE_REPORT_DIR)
    except OSError as exc:
        print(f"[错误] 无法清理旧的报告目录：{exc}", file=sys.stderr)
        return 2

    command = build_pytest_command(args)
    print("[执行] " + " ".join(command))
    try:
        test_exit_code = subprocess.run(command, cwd=PROJECT_ROOT, check=False).returncode
    except OSError as exc:
        print(f"[错误] 无法启动 Pytest：{exc}", file=sys.stderr)
        return 2

    result_files = list(ALLURE_RESULTS_DIR.glob("*-result.json"))
    if not result_files:
        print("[提示] 没有可用的 Allure 测试结果，跳过 HTML 报告生成。", file=sys.stderr)
        return test_exit_code if test_exit_code != 0 else 2

    if args.no_report:
        print(f"[提示] 已跳过 HTML 生成，Allure 原始结果位于：{ALLURE_RESULTS_DIR}")
        return test_exit_code

    report_ok = generate_allure_report(single_file=not args.multi_file)
    if not report_ok:
        return test_exit_code if test_exit_code != 0 else 2

    print(f"[完成] Allure 报告：{ALLURE_REPORT_DIR / 'index.html'}")
    if test_exit_code == 0:
        if args.multi_file:
            print(
                "[查看] 多文件报告需通过 HTTP 服务访问："
                f'allure open "{ALLURE_REPORT_DIR}"'
            )
        else:
            print("[查看] 默认报告为单文件，可直接用浏览器双击打开上述 index.html。")
    else:
        print(f"[提示] 测试未全部通过（退出码 {test_exit_code}），报告仍已生成，请打开查看失败详情。")
    return test_exit_code


if __name__ == "__main__":
    raise SystemExit(main())
