"""Pruebas unitarias de la regla que ubica los enum en enums/ con el sufijo _enum.py."""

from pathlib import Path

import pytest
from enum_rules import find_misplaced_enums


def _write(root: Path, relative: str, source: str) -> Path:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(source, encoding="utf-8")
    return path


_ENUM_SOURCE = "from enum import StrEnum\n\n\nclass Color(StrEnum):\n    RED = 'RED'\n"


def test_enum_in_enums_folder_with_suffix_complies(tmp_path: Path) -> None:
    file = _write(tmp_path, "src/pkg/domain/enums/color_enum.py", _ENUM_SOURCE)

    assert find_misplaced_enums([file], tmp_path) == []


@pytest.mark.parametrize("base", ["Enum", "StrEnum", "IntEnum", "Flag", "IntFlag"])
def test_detects_each_enum_kind_outside_enums_folder(tmp_path: Path, base: str) -> None:
    source = f"from enum import {base}\n\n\nclass Color({base}):\n    RED = 1\n"
    file = _write(tmp_path, "src/pkg/domain/color.py", source)

    violations = find_misplaced_enums([file], tmp_path)

    assert len(violations) == 1
    assert "Color" in violations[0]
    assert "enums/" in violations[0]


def test_detects_enum_referenced_through_module(tmp_path: Path) -> None:
    source = "import enum\n\n\nclass Color(enum.StrEnum):\n    RED = 'RED'\n"
    file = _write(tmp_path, "src/pkg/domain/color.py", source)

    assert len(find_misplaced_enums([file], tmp_path)) == 1


def test_enum_in_enums_folder_without_suffix_fails(tmp_path: Path) -> None:
    file = _write(tmp_path, "src/pkg/domain/enums/color.py", _ENUM_SOURCE)

    violations = find_misplaced_enums([file], tmp_path)

    assert len(violations) == 1
    assert "_enum.py" in violations[0]


def test_enum_with_suffix_outside_enums_folder_fails(tmp_path: Path) -> None:
    file = _write(tmp_path, "src/pkg/domain/color_enum.py", _ENUM_SOURCE)

    assert len(find_misplaced_enums([file], tmp_path)) == 1


def test_non_enum_classes_are_ignored(tmp_path: Path) -> None:
    source = "class Color:\n    RED = 1\n\n\nclass Otro(Color):\n    pass\n"
    file = _write(tmp_path, "src/pkg/domain/color.py", source)

    assert find_misplaced_enums([file], tmp_path) == []


def test_path_is_reported_relative_to_root(tmp_path: Path) -> None:
    file = _write(tmp_path, "src/pkg/domain/color.py", _ENUM_SOURCE)

    assert find_misplaced_enums([file], tmp_path)[0].startswith("src/pkg/domain/color.py")
