# Contributing to DevClean

Thank you for your interest in contributing to **DevClean**! This guide covers setting up your local environment, running quality gates, and following the project's architecture conventions.

## Development Setup

DevClean uses `setuptools` with a `src/` layout and requires Python 3.10+.

```bash
# 1. Clone the repository
git clone https://github.com/JosephJonathanFernandes/DevClean.git
cd DevClean

# 2. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# 3. Install in editable mode with dev dependencies
python -m pip install -e ".[dev]"

# 4. (Optional) Install pre-commit hooks
pre-commit install
```

## Quality Gates

Before opening a pull request, please ensure all CI quality gates pass:

```bash
# Linting & formatting
ruff check src/ tests/
ruff format --check src/ tests/

# Static type checking
mypy src/

# Architecture boundary enforcement
lint-imports

# Full test suite (unit, integration, property-based)
pytest
```

For a fast local iteration loop:

```bash
pytest tests/unit -q -p no:cacheprovider -o addopts=
```

## Architecture & Conventions

DevClean follows a **unidirectional hexagonal (clean) architecture**, enforced automatically by `import-linter`:

```
presentation   -> CLI, presenter, progress, HTML report
infrastructure -> analyzers/detectors, executor, platform services, config
application    -> pipeline, registry, use cases, recommendation engine, planner
domain         -> entities, enums, events, service interfaces (no I/O)
```

Imports may only point downward (`presentation` -> `infrastructure` -> `application` -> `domain`).

### Key Invariants

- **Read-only analyzers**: Analyzers must be filesystem-first and strictly read-only. Never shell out to external CLIs (`docker`, `git`, `wsl`, etc.) during a scan.
- **Platform abstraction**: Use `ScanContext.services` (`PlatformServices`) for paths, filesystem, clock, and environment; never hardcode OS paths.
- **Deterministic output**: Analyzers must yield items sorted by `(category.value, str(path), -size_bytes)`.
- **Cancellation**: Check `context.cancelled()` during long directory traversals.
- **Adding a built-in analyzer**: Register it in all three places:
  1. `[project.entry-points."devclean.analyzers"]` in `pyproject.toml`
  2. `main._build_pipeline`
  3. `_build_use_case` in `src/devclean/__init__.py`

## Pull Request Process

1. Fork the repository and create a feature branch from `main`.
2. Keep changes focused and include unit/integration tests for new behavior.
3. Update documentation (and `CHANGELOG.md` if user-facing) as needed.
4. Ensure `ruff`, `mypy`, `lint-imports`, and `pytest` all pass.
5. Open a pull request using the PR template.
