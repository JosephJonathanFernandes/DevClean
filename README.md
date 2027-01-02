# DevClean

[![CI](https://github.com/JosephJonathanFernandes/DevClean/actions/workflows/ci.yml/badge.svg)](https://github.com/JosephJonathanFernandes/DevClean/actions)
[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green)](https://github.com/JosephJonathanFernandes/DevClean/blob/main/LICENSE)
[![Release](https://img.shields.io/github/v/release/JosephJonathanFernandes/DevClean)](https://github.com/JosephJonathanFernandes/DevClean/releases)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![MyPy](https://img.shields.io/badge/mypy-checked-blue)](http://mypy-lang.org/)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)](https://github.com/JosephJonathanFernandes/DevClean)

**DevClean** is an intelligent, filesystem-first storage auditor and transactional cleanup engine for developer workstations.

It helps you discover gigabytes of forgotten artifacts—like massive Python virtual environments, unreferenced Docker images, or stale `node_modules`—and offers explainable, safe recommendations on what to clean up.

![DevClean Demo](https://raw.githubusercontent.com/JosephJonathanFernandes/DevClean/main/docs/assets/demo.gif)

*Sample data captured against an isolated synthetic test fixture (no real user paths). [Watch/download MP4](https://github.com/JosephJonathanFernandes/DevClean/raw/main/docs/assets/demo.mp4).*

## Engineering Highlights

- **Unidirectional Hexagonal Architecture**: Strict 4-layer separation (`presentation` → `infrastructure` → `application` → `domain`) enforced in CI via `import-linter`.
- **Event-Driven & Concurrent**: Analyzers run concurrently via `ThreadPoolExecutor` and emit lifecycle events for zero-polling CLI progress.
- **Transactional Safety**: Immutable `CleanupPlan` previews, dry-run by default, and `~/.devclean/trash/` rollback (`devclean undo`).
- **Production-Grade Quality**: Strict `mypy` type checking, `ruff` linting/formatting, property-based tests (Hypothesis), snapshot tests, and a 3-OS × 4-Python-version CI matrix.
- **Zero-Telemetry Privacy**: Strictly read-only, filesystem-first scanning without shelling out to external CLIs or making network calls.

## Installation

### Python (recommended)
```bash
# Isolated CLI install via pipx
pipx install devclean-cli

# Or run without installing via uv
uvx --from devclean-cli devclean scan

# Or install with pip
pip install devclean-cli

devclean --help
```

### Homebrew (macOS / Linux)
```bash
brew install JosephJonathanFernandes/tap/devclean
```

### Scoop (Windows)
```bash
scoop bucket add devclean https://github.com/JosephJonathanFernandes/scoop-bucket
scoop install devclean
```

### Standalone Binaries (no Python required)
Download prebuilt executables for Windows (`win-x64`), macOS (`macos-arm64`), and Linux (`linux-x64`) plus `SHA256SUMS.txt` from [GitHub Releases](https://github.com/JosephJonathanFernandes/DevClean/releases/tag/v1.2.0).

## Architecture

DevClean is built on a unidirectional, hexagonal architecture that explicitly separates discovery, policy, planning, and execution. The presentation layer strictly observes this engine.

```mermaid
graph TD
    UI[Presentation / CLI]
    UC[Use Cases]
    RE[Recommendation Engine]
    PL[Cleanup Planner]
    EX[Cleanup Executor]
    FS[Filesystem]
    
    UI -->|Triggers| UC
    UC -->|Provides Facts| RE
    RE -->|Applies Policy| PL
    PL -->|Creates Immutable Plan| EX
    EX -->|Mutates| FS
```

## Safety & Privacy Guarantees
DevClean is designed for environments where a wrong deletion could ruin a developer's day, and where absolute privacy is non-negotiable.

- **Zero Telemetry**: No analytics, no tracking, and no external API calls during built-in analysis. See our strict [PRIVACY.md](https://github.com/JosephJonathanFernandes/DevClean/blob/main/PRIVACY.md) policy.
- **Dry-Run by Default**: Scanning (`devclean scan`) is strictly read-only and never alters your filesystem.
- **Transactional Execution**: The engine creates an immutable `CleanupPlan` that previews the exact bytes to be freed before making any destructive calls.
- **Explainable rules**: Every recommendation explicitly tells you *why* an artifact is considered stale or safe to remove.
- **Execution History**: The engine maintains a robust, local JSON audit log of every cleanup transaction it performs.

---

## Features

- **Filesystem-first**: deterministic, read-only inspection without relying on third-party CLIs during scans.
- **Explainable recommendations**: every finding carries its reason, risk level, and rollback strategy.
- **Transactional cleanup**: immutable plans preview exact bytes before anything is deleted.
- **Plugin system**: analyzers load via standard Python `importlib.metadata.entry_points`; failures are isolated per analyzer.
- **Event-driven progress**: zero UI polling; CLI components react asynchronously to backend lifecycle events.
- **Machine-readable**: emits schemas natively (`--json`, `--ndjson`) for CI/CD automation and `devclean diff` support.
- **Dry-run by default**: `scan` never mutates the filesystem; cleanup requires explicit confirmation or `--yes`.
- **Audit history**: local JSON log of every cleanup transaction.
- **Cross-platform**: Windows, macOS, and Linux with OS-appropriate path resolution.
- **Safe rollback / undo**: items move to `~/.devclean/trash/` and restore with `devclean undo`.
- **Zero telemetry**: no analytics, tracking, or external API calls during built-in analysis.
- **Node.js support**: `node_modules`, npm/pnpm/Yarn caches.
- **Duplicate detection**: SHA-256 content hashing across scanned roots.
- **Parallel scanning**: analyzers run concurrently via `ThreadPoolExecutor` for faster scans on multi-core machines.
- **Watch mode**: periodic re-scan with delta reporting (`--once`/`--json` included).
- **HTML treemap report**: interactive D3.js visualization with risk/category breakdowns and insights.
- **Glob excludes**: fnmatch patterns via config, `--exclude`, and `--exclude-glob` (`*.log`, `temp/*`, etc.).
- **Toolchain caches**: Go modules, Rust cargo, .NET NuGet, JetBrains.

## Supported Analyzers
| Analyzer | Detects |
|----------|---------|
| **Python** | pip cache, virtualenvs, conda envs, Python installations |
| **Node.js** | node_modules, npm cache, pnpm store, Yarn cache |
| **Chrome** | AI models, browser cache, user profiles |
| **Docker** | volumes, build cache, backend data |
| **WSL** | distro virtual disks |
| **Duplicate** | Identical files (SHA-256 content hash) |
| **Toolchain** | Go module cache, Rust cargo, .NET NuGet, JetBrains caches |

## Screenshots

*Sample data captured against an isolated synthetic test fixture (no real user paths).*

### Scan Summary
![DevClean Scan Summary](https://raw.githubusercontent.com/JosephJonathanFernandes/DevClean/main/docs/assets/scan-summary.png)

### Cleanup Preview & Safety Guarantee
![DevClean Cleanup Preview](https://raw.githubusercontent.com/JosephJonathanFernandes/DevClean/main/docs/assets/cleanup-preview.png)

### Interactive HTML Treemap Report
![DevClean HTML Treemap Report](https://raw.githubusercontent.com/JosephJonathanFernandes/DevClean/main/docs/assets/html-report.png)

## Usage Workflows

### 1. Interactive Assessment & Cleanup
```bash
devclean scan
devclean cleanup --preview
devclean cleanup
```

### 2. Standalone HTML Reporting
```bash
devclean report --html report.html
```

### 3. Pipeline Automation
```bash
devclean cleanup --preview
if [ $? -eq 3 ]; then
    echo "Cleanup actions are available. Triggering automated execution..."
    devclean cleanup --policy aggressive --yes
fi
```

### 4. Rich Diagnostics
```bash
devclean doctor
devclean version --verbose
```

### 5. Configuration
```bash
devclean config-init
```

Profiles group per-workflow overrides in `~/.devclean/config.toml`:

```toml
[profile.ci]
exclude = ["node_modules", "dist"]
exclude_globs = ["*.log"]
auto_exclude_system_dirs = true
policy = "conservative"
format = "json"
```

```bash
devclean scan --profile ci
devclean cleanup --profile ci --yes
devclean report --profile ci
```

### 6. Undo / Rollback
```bash
devclean undo
# Undo all recorded cleanups
devclean undo --all
```

### 7. Watch Mode (Periodic Re-scan)
```bash
# Scan every 60 seconds (default)
devclean watch

# Scan every 30 seconds on a specific path
devclean watch --interval 30 ./projects

# One machine-readable scan (useful in scripts)
devclean watch --once --json ./projects
```

### 8. Report Diffing
```bash
devclean report --json before.json
# ... days later ...
devclean report --json after.json
devclean diff before.json after.json
```

### 9. Targeted Scans and History
```bash
# Extra excludes on top of the config file (repeatable)
devclean scan --exclude node_modules --exclude-glob "*.log" ./projects

# Most recent 5 cleanup executions
devclean history --limit 5
```

## Documentation
- [Contributing Guide](https://github.com/JosephJonathanFernandes/DevClean/blob/main/CONTRIBUTING.md)
- [Changelog](https://github.com/JosephJonathanFernandes/DevClean/blob/main/CHANGELOG.md)
- [Architecture Decision Records (ADRs)](https://github.com/JosephJonathanFernandes/DevClean/tree/main/docs/ADR)
- [Security Policy](https://github.com/JosephJonathanFernandes/DevClean/blob/main/SECURITY.md)
- [API Stability Guarantees](https://github.com/JosephJonathanFernandes/DevClean/blob/main/docs/api_stability.md)
- [Performance Benchmarks](https://github.com/JosephJonathanFernandes/DevClean/blob/main/docs/performance.md)

## Development

```bash
# Setup
python -m pip install -e ".[dev]"

# Formatting and Type-checking
ruff check src/ tests/
ruff format --check src/ tests/
mypy src/

# Architecture Enforcement
lint-imports

# Testing
pytest
```

## License
MIT
