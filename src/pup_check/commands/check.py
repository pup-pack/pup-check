"""Check the repository for self-consistency."""

from pathlib import Path
import sys

from pup_core.base.errors import PupCoreError
from pup_core.base.types import RepositoryContext
from pup_core.inspect.detect import detect_repository
from pup_core.inspect.discover import discover_repositories

from pup_check.base.types import CheckResult
from pup_check.checks.entry_points import check_entry_points
from pup_check.checks.files import check_required_files
from pup_check.checks.packages import check_package_structure
from pup_check.checks.pyproject import check_pyproject
from pup_check.write_terminal import print_check_results

__all__ = ["run"]

_NOT_APPLICABLE = "[pup-check] NOT APPLICABLE: no Python project markers"


def run(
    *,
    root: Path | None = None,
    recursive: bool = False,
) -> int:
    """Check a repository for deterministic internal consistency.

    Args:
        root: Repository root or recursive search root.
            If None, detect the current repository root in single-repository
            mode or use the current directory in recursive mode.
        recursive: Whether to discover and check repositories recursively.

    Returns:
        Process exit code. Zero means all applicable checks passed
        and no inspection or discovery errors occurred.
        A single repository that is not a Python project also returns zero.
    """
    if recursive:
        return _check_recursive(root if root is not None else Path.cwd())

    repository = detect_repository(root)

    # WHY: Use the same rule as recursive mode so both modes agree.
    if not _is_applicable(repository):
        print(f"[pup-check] repository: {repository.root}")
        print(_NOT_APPLICABLE)
        return 0

    results = _evaluate_repository(repository)
    print_check_results(repository, results)

    return 0 if all(result.passed for result in results) else 1


def _evaluate_repository(repository: RepositoryContext) -> list[CheckResult]:
    """Evaluate one repository using the existing consistency checks."""
    results: list[CheckResult] = []

    results.extend(check_required_files(repository))

    pyproject_result = check_pyproject(repository.root)
    results.append(pyproject_result)

    if pyproject_result.passed:
        results.append(check_package_structure(repository))
        results.extend(check_entry_points(repository.root))

    return results


def _is_applicable(repository: RepositoryContext) -> bool:
    """Identify Python projects without treating every repository as one."""
    return "pyproject.toml" in repository.files or (
        "src/" in repository.files and bool(repository.src_package)
    )


def _check_recursive(root: Path) -> int:
    """Check discovered repositories independently and report aggregate results."""
    discovery = discover_repositories(root)

    print("[pup-check] RECURSIVE CHECK")
    print(f"[pup-check] search root: {discovery.root}")
    print()

    for issue in discovery.errors:
        print(f"[pup-check] ERROR: {issue.path}: {issue.reason}", file=sys.stderr)

    for issue in discovery.skipped:
        print(f"[pup-check] SKIPPED: {issue.path}: {issue.reason}")

    if not discovery.repositories:
        print("[pup-check] ERROR: no Git repositories found", file=sys.stderr)

    succeeded = 0
    failed = 0
    not_applicable = 0
    inspection_errors = 0
    passed_checks = 0
    failed_checks = 0

    for discovered in discovery.repositories:
        print(f"[pup-check] repository: {discovered.root}")

        try:
            repository = detect_repository(discovered.root)

            if not _is_applicable(repository):
                print(_NOT_APPLICABLE)
                not_applicable += 1
                continue

            results = _evaluate_repository(repository)
            print_check_results(repository, results)

            failures = sum(not result.passed for result in results)
            passed_checks += len(results) - failures
            failed_checks += failures

            if failures:
                failed += 1
            else:
                succeeded += 1

        except (PupCoreError, OSError, ValueError, RuntimeError) as exc:
            inspection_errors += 1
            print(
                f"[pup-check] ERROR: {discovered.root}: {type(exc).__name__}: {exc}",
                file=sys.stderr,
            )

        finally:
            print()

    print("[pup-check] RECURSIVE CHECK SUMMARY")
    print(f"[pup-check] search root: {discovery.root}")
    print(f"[pup-check] repositories found: {len(discovery.repositories)}")
    print(f"[pup-check] repositories checked: {succeeded + failed}")
    print(f"[pup-check] repositories passed: {succeeded}")
    print(f"[pup-check] repositories failed: {failed}")
    print(f"[pup-check] repositories not applicable: {not_applicable}")
    print(f"[pup-check] inspection errors: {inspection_errors}")
    print(f"[pup-check] discovery errors: {len(discovery.errors)}")
    print(f"[pup-check] linked entries skipped: {len(discovery.skipped)}")
    print(f"[pup-check] checks: {passed_checks} passed, {failed_checks} failed")

    if not discovery.repositories or failed or inspection_errors or discovery.errors:
        return 1

    return 0
