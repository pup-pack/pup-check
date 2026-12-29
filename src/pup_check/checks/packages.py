"""Python package structure checks."""

from pup_core.base.errors import PyprojectError, UnsafePathError
from pup_core.base.types import RepositoryContext
from pup_core.inspect.pyproject import inspect_pyproject
from pup_core.paths.safe import safe_repo_path

from pup_check.base.types import CheckResult

__all__ = ["check_package_structure"]


def check_package_structure(context: RepositoryContext) -> CheckResult:
    """Check package structure against declared project metadata."""
    try:
        info = inspect_pyproject(context.root)
    except PyprojectError as exc:
        return CheckResult(
            name="package structure",
            passed=False,
            detail=str(exc),
        )

    if info.hatch_wheel_packages:
        return _check_declared_packages(context, info.hatch_wheel_packages)

    if not info.build_backend:
        return CheckResult(
            name="package structure",
            passed=True,
            detail="no build backend declared; check not applicable",
        )

    if context.src_package:
        return CheckResult(
            name="package structure",
            passed=True,
            detail=f"detected package {context.src_package}",
        )

    return CheckResult(
        name="package structure",
        passed=True,
        detail="no declared package paths; package layout not verified",
    )


def _check_declared_packages(
    context: RepositoryContext,
    packages: tuple[str, ...],
) -> CheckResult:
    """Check that explicitly declared Hatch wheel package paths exist."""
    for package in packages:
        try:
            path = safe_repo_path(context.root, package)
        except UnsafePathError as exc:
            return CheckResult(
                name="package structure",
                passed=False,
                detail=str(exc),
            )

        if not path.exists():
            return CheckResult(
                name="package structure",
                passed=False,
                detail=f"declared Hatch wheel package path not found: {package}",
            )

    return CheckResult(
        name="package structure",
        passed=True,
        detail=f"declared Hatch wheel package paths exist: {', '.join(packages)}",
    )
