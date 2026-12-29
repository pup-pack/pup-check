"""Tests for declaration-driven package structure checks."""

from pathlib import Path

import pytest

from pup_check.commands import check

_PROJECT = '[project]\nname = "example-project"\nversion = "0.1.0"\n'

_BUILD = '[build-system]\nrequires = ["hatchling"]\nbuild-backend = "hatchling.build"\n'

_WHEEL = "[tool.hatch.build.targets.wheel]\n"


@pytest.mark.parametrize(
    ("metadata", "files", "expected_exit", "expected_detail"),
    [
        (
            "",
            ("src/model.als", "src/generate.py"),
            0,
            "no build backend declared; check not applicable",
        ),
        (
            _BUILD + _WHEEL + 'packages = ["src"]\n',
            ("src/__init__.py", "src/app.py"),
            0,
            "declared Hatch wheel package paths exist: src",
        ),
        (
            _BUILD + _WHEEL + 'packages = ["src/example_project"]\n',
            ("src/example_project/model.py",),
            0,
            "declared Hatch wheel package paths exist: src/example_project",
        ),
        (
            _BUILD + _WHEEL + 'packages = ["src/example_project"]\n',
            ("src/unrelated/__init__.py",),
            1,
            "declared Hatch wheel package path not found: src/example_project",
        ),
        (
            _BUILD + _WHEEL + 'packages = ["src/example_project"]\n',
            (),
            1,
            "declared Hatch wheel package path not found: src/example_project",
        ),
        (
            _BUILD,
            ("src/model.als",),
            0,
            "no declared package paths; package layout not verified",
        ),
    ],
)
def test_package_layout(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    metadata: str,
    files: tuple[str, ...],
    expected_exit: int,
    expected_detail: str,
) -> None:
    """Check package declarations independently of source directory layout."""
    (tmp_path / ".git").mkdir()
    (tmp_path / "pyproject.toml").write_text(
        _PROJECT + metadata,
        encoding="utf-8",
    )

    for relative_path in files:
        path = tmp_path / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("", encoding="utf-8")

    assert check.run(root=tmp_path) == expected_exit
    assert expected_detail in capsys.readouterr().out
