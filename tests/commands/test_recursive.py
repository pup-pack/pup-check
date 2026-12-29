"""Tests for recursive repository checking."""

from pathlib import Path
import subprocess

from pytest import CaptureFixture, MonkeyPatch

from pup_check.cli import main
from pup_check.commands import check


def _repository(path: Path, metadata: str | None = None) -> Path:
    """Create a temporary repository for testing."""
    path.mkdir(parents=True)
    subprocess.run(
        ["git", "init", "-q"],
        cwd=path,
        check=True,
        capture_output=True,
    )

    if metadata is not None:
        (path / "pyproject.toml").write_text(metadata, encoding="utf-8")

    return path


def test_recursive_mixed_repositories(
    tmp_path: Path,
    capsys: CaptureFixture[str],
) -> None:
    """Check applicable repositories independently and prune boundaries."""
    good = _repository(
        tmp_path / "a" / "deep" / "good",
        '[project]\nname="good"\n',
    )
    _repository(good / "nested")
    _repository(tmp_path / "b-bad", "[project]\n")
    _repository(tmp_path / "c-non-python")
    _repository(
        tmp_path / "z-good",
        '[project]\nname="z-good"\n',
    )

    exit_code = main(["--root", str(tmp_path), "--recursive"])
    captured = capsys.readouterr()

    assert exit_code == 1
    assert "repositories found: 4" in captured.out
    assert "repositories checked: 3" in captured.out
    assert "repositories passed: 2" in captured.out
    assert "repositories failed: 1" in captured.out
    assert "repositories not applicable: 1" in captured.out
    assert "discovery errors: 0" in captured.out
    assert "repo: nested" not in captured.out
    assert "repo: z-good" in captured.out


def test_recursive_missing_pyproject(
    tmp_path: Path,
    capsys: CaptureFixture[str],
) -> None:
    """A detected src package without project metadata remains a defect."""
    repo = _repository(tmp_path / "missing-metadata")
    package = repo / "src" / "example"
    package.mkdir(parents=True)
    (package / "__init__.py").write_text("", encoding="utf-8")

    assert check.run(root=tmp_path, recursive=True) == 1

    captured = capsys.readouterr()
    assert "FAIL  file pyproject.toml: missing" in captured.out
    assert "repositories failed: 1" in captured.out


def test_recursive_discovery_error(
    tmp_path: Path,
    capsys: CaptureFixture[str],
) -> None:
    """An invalid Git marker does not prevent checking another repository."""
    (tmp_path / "invalid" / ".git").mkdir(parents=True)
    _repository(tmp_path / "valid", '[project]\nname="valid"\n')

    assert check.run(root=tmp_path, recursive=True) == 1

    captured = capsys.readouterr()
    assert "repositories passed: 1" in captured.out
    assert "discovery errors: 1" in captured.out
    assert "[pup-check] ERROR:" in captured.err


def test_recursive_current_directory(
    tmp_path: Path,
    capsys: CaptureFixture[str],
    monkeypatch: MonkeyPatch,
) -> None:
    """Recursive mode defaults to the current directory."""
    _repository(tmp_path / "example", '[project]\nname="example"\n')
    monkeypatch.chdir(tmp_path)

    assert main(["--recursive"]) == 0

    captured = capsys.readouterr()
    assert "repositories passed: 1" in captured.out


def test_recursive_empty_root(
    tmp_path: Path,
    capsys: CaptureFixture[str],
) -> None:
    """An empty search is reported explicitly."""
    assert check.run(root=tmp_path, recursive=True) == 1

    captured = capsys.readouterr()
    assert "repositories found: 0" in captured.out
    assert "no Git repositories found" in captured.err
