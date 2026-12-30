"""Small helpers for reading JSON test data relative to the project root."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from common.paths import PROJECT_ROOT


def load_json(relative_path: str | Path) -> Any:
    """Read UTF-8 JSON from a project-relative path or an absolute path."""
    path = Path(relative_path)
    if not path.is_absolute():
        path = PROJECT_ROOT / path
    try:
        content = path.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"测试数据文件不存在：{path}") from exc
    try:
        return json.loads(content)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"测试数据文件不是有效的 JSON：{path}（第 {exc.lineno} 行第 {exc.colno} 列）"
        ) from exc
