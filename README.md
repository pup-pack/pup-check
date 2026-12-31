# pup-check: Professional Python Project: Repo Self Consistency Checker

[![PyPI](https://img.shields.io/pypi/v/pup-check?logo=pypi&label=pypi)](https://pypi.org/project/pup-check/)
[![Docs Site](https://img.shields.io/badge/docs-site-blue?logo=github)](https://pup-pack.github.io/pup-check/)
[![Repo](https://img.shields.io/badge/repo-GitHub-black?logo=github)](https://github.com/pup-pack/pup-check)
[![Python 3.15](https://img.shields.io/badge/python-3.15%2B-blue?logo=python)](https://github.com/pup-pack/pup-check/blob/main/pyproject.toml)
[![uv managed](https://img.shields.io/badge/uv-managed-DE5FE9)](https://docs.astral.sh/uv/)
[![ty type checked](https://img.shields.io/badge/ty-type_checked-2F80ED)](https://docs.astral.sh/ty/)
[![Zensical docs](https://img.shields.io/badge/Zensical-docs-purple)](https://zensical.org/)
[![MIT](https://img.shields.io/badge/license-MIT-yellow.svg)](https://github.com/pup-pack/pup-check/blob/main/LICENSE)

[![CI](https://github.com/pup-pack/pup-check/actions/workflows/ci-python-zensical.yml/badge.svg?branch=main)](https://github.com/pup-pack/pup-check/actions/workflows/ci-python-zensical.yml)
[![Docs-Deploy](https://github.com/pup-pack/pup-check/actions/workflows/deploy-zensical.yml/badge.svg?branch=main)](https://github.com/pup-pack/pup-check/actions/workflows/deploy-zensical.yml)
[![Pre-Release](https://github.com/pup-pack/pup-check/actions/workflows/pre-release.yml/badge.svg?branch=main)](https://github.com/pup-pack/pup-check/actions/workflows/pre-release.yml)
[![Release](https://github.com/pup-pack/pup-check/actions/workflows/release-pypi.yml/badge.svg)](https://github.com/pup-pack/pup-check/actions/workflows/release-pypi.yml)
[![Links](https://github.com/pup-pack/pup-check/actions/workflows/links.yml/badge.svg?branch=main)](https://github.com/pup-pack/pup-check/actions/workflows/links.yml)
[![Dependabot](https://img.shields.io/badge/Dependabot-enabled-brightgreen.svg)](https://github.com/pup-pack/pup-check/security)

<img
src="https://raw.githubusercontent.com/pup-pack/pup-check/main/docs/images/pup.png"
alt="pup logo"
width="110">

> Opinionated professional Python repository self-consistency checker

Part of the PUP Pack (Professional Upkeep of Projects).

## Purpose

Professional Python repositories contain many declarations that should agree
with one another.

Examples include:

- project and package names
- `src/` package structure
- `pyproject.toml` metadata
- command-line entry points
- Python module paths
- dependency declarations
- Python version declarations
- repository-relative file paths
- workflow and tooling configuration

Small inconsistencies can remain unnoticed until a command, build, test,
documentation workflow, or release fails.

`pup-check` performs deterministic checks for internal repository consistency
and reports problems that should be reviewed.

## Check a Repository

```shell
# check the current repository
uvx pup-check@latest

# check a repository in another folder
uvx pup-check@latest --root C:\Repos\my-project

# show the version
uvx pup-check@latest --version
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

## Complementary Tools

The [Scientific Python Development Guide](https://learn.scientific-python.org/development/)
provides additional guidance for maintaining professional Python projects.

For an independent review against its recommendations, run:

```shell
# show all checks
uvx "sp-repo-review[cli]" .

# show only failed checks, skipping those handled differently here
uvx "sp-repo-review[cli]" . --show err --ignore "PY006,PY007,GH104,MY100,PC,SEC001"
```

The skipped checks cover opinionated conventions used in pup-pack:

- `PY006`, `PC`: Git hooks are configured in `prek.toml`.
- `PY007`: `sit.ps1` and `sit.sh` run the project tasks.
- `GH104`: SBOM artifacts are named after their files.
- `MY100`: `ty` runs with its default settings.
- `SEC001`: `zizmor` runs during the release procedure.

These checks complement `pup-check`.
Some recommendations may not apply to every project.

## Annotations

[.annotations/annotations.md](https://github.com/pup-pack/pup-check/blob/main/.annotations/annotations.md)

## Changelog

[CHANGELOG.md](https://github.com/pup-pack/pup-check/blob/main/CHANGELOG.md)

## Citation

[CITATION.cff](https://github.com/pup-pack/pup-check/blob/main/CITATION.cff)

## Contributing

[CONTRIBUTING.md](https://github.com/pup-pack/pup-check/blob/main/CONTRIBUTING.md)

## Documentation

[Documentation](https://pup-pack.github.io/pup-check/)

## License

[MIT](https://github.com/pup-pack/pup-check/blob/main/LICENSE)

## PUP Pack

This command-line tool is part of the
[Professional Upkeep of Projects (PUP) tools](https://github.com/pup-pack).
