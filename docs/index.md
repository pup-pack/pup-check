# pup-check

<img
src="./images/pup.png"
alt="pup logo"
width="110">

`pup-check` checks a Python repository for deterministic internal consistency.
It compares related repository declarations and structure and reports
inconsistencies.

## Purpose

Professional Python repositories contain declarations and structures that
should agree with one another.
Examples include:

- project and package names
- `src/` package structure
- `pyproject.toml` metadata
- command-line entry points
- Python module paths

Small inconsistencies can remain unnoticed until a command, build, test,
documentation workflow, or release fails.

`pup-check` performs deterministic checks for internal repository consistency
and reports detected problems.

## Check a Repository

```shell
uvx pup-check@latest
```

A successful check returns exit code `0`.
A failed consistency check returns a nonzero exit code and reports the
detected problem.

Python consistency checks apply to repositories with `pyproject.toml`
or a `src/` folder containing a Python package (`__init__.py`).
Other repositories are reported as not applicable and return exit code `0`.

## Check Repositories Recursively

```shell
uvx pup-check@latest --recursive
uvx pup-check@latest --root C:\Repos --recursive
```

Recursive mode discovers Git repositories at arbitrary directory depths.
Repositories are checked independently in deterministic order.

The same applicability rule is used for each repository.

Discovery stops at repository boundaries and does not follow symbolic links
or directory junctions.

The command reports individual results and an aggregate summary.
A failed check, inspection error, discovery error, or empty repository search
returns a nonzero exit code.

All checks are read-only.

## Checks

This release checks:

- `pyproject.toml` exists
- `pyproject.toml` can be read and identifies the project
- explicitly declared Hatch wheel package paths exist
- Python package structure is evaluated according to project metadata
- modules referenced by `[project.scripts]` entry points exist

## See Also

- [API](./api.md)
- [Contributing](https://github.com/pup-pack/pup-check/blob/main/CONTRIBUTING.md)

## PUP Pack

This command-line tool is part of the
[Professional Upkeep of Projects (PUP) tools](https://github.com/pup-pack).
