# Security Policy

DevClean inspects developer filesystems and performs optional, user-approved cleanup transactions. Safety and privacy are core invariants of the project.

## Reporting a Vulnerability or Unsafe Deletion

If you discover:
- an unexpected or unsafe deletion,
- a path-confinement bypass (allowing `CleanupExecutor` to touch files outside `allowed_roots`),
- a rollback / undo bug that loses data, or
- unintended data exposure or telemetry,

please report it **privately** rather than posting exploit details in a public issue:

1. **Preferred:** Open a private advisory via GitHub Security Advisories at:
   https://github.com/JosephJonathanFernandes/DevClean/security/advisories/new
2. **Fallback:** Open a minimal issue at:
   https://github.com/JosephJonathanFernandes/DevClean/issues
   without sharing personal paths or sensitive file contents.

Please include:
- DevClean version (`devclean version --verbose`),
- OS and Python version,
- steps to reproduce (preferably against a throwaway fixture directory), and
- what happened versus what you expected.

## Supported Versions

| Version | Supported |
| ------- | --------- |
| `1.1.x` | Yes       |
| `< 1.1` | No        |

## Built-In Safety Guarantees

- **Zero telemetry:** Built-in analyzers make no network or external API calls (see [PRIVACY.md](PRIVACY.md)).
- **Dry-run by default:** `devclean scan` and `devclean cleanup --preview` never mutate disk.
- **Path confinement:** `CleanupExecutor` refuses any operation targeting paths outside `allowed_roots`.
- **Reversible trash:** Both directory and duplicate-file cleanups move items to `~/.devclean/trash/` so `devclean undo` can restore them.
- **Protected categories:** Installed Python packages, virtual environments (`.venv`, Conda), Chrome user profiles, and unique user documents are never scheduled for cleanup under any built-in policy (`conservative`, `balanced`, or `aggressive`).
