🌐 [Türkçe](README.md) | **English**

<div align="center">

# Antigravity Dev Team (`agy-dev-team`)

**Token-efficient multi-agent software engineering suite powered by Graphify (Tree-sitter AST/MCP).**

![Version](https://img.shields.io/badge/version-2.0.0-blue?style=flat-square)
![Platforms](https://img.shields.io/badge/platforms-Antigravity%20%C2%B7%20Claude%20Code%20%C2%B7%20Codex-6e5494?style=flat-square)
![Python](https://img.shields.io/badge/python-3.9%2B-3776ab?style=flat-square)
![Zero Dependencies](https://img.shields.io/badge/installer-zero%20dependencies-2ea44f?style=flat-square)

**Author:** Muhammed Selim Erkühük · [Agent Guide](docs/AGENTS.en.md) · [Platform Reference](docs/PLATFORMS.en.md) · [Changelog](CHANGELOG.md)

</div>

---

## Quick Start

```bash
git clone <repo-url>
cd Agent
```

**Launch the interactive installer:**

```powershell
# Windows (PowerShell)
.\install.ps1
```

```bash
# macOS / Linux
chmod +x install.sh && ./install.sh
```

```bash
# Direct Python (cross-platform)
python install.py
```

**Install directly for a single platform or all platforms:**

```bash
# Antigravity
python install.py --target antigravity --non-interactive

# Claude Code
python install.py --target claude --non-interactive

# OpenAI Codex CLI
python install.py --target codex --non-interactive

# All platforms (auto-installs Graphify if missing)
python install.py --target all --non-interactive --install-graphify
```

---

## How to Use

After installing, open Antigravity, Claude Code, or Codex and simply describe your task in plain language:

1. **Automatic Routing (Recommended):** No special syntax needed — small tasks are solved directly, while larger multi-file or critical tasks are automatically delegated to the right specialist (`modular-coder`, `flutter-specialist`, `qa-tester`, `code-reviewer`).
   ```text
   Map this repository's architecture with Graphify and summarize the core modules
   Add a new login service endpoint, run tests, and review the diff
   Fix the layout overflow on this Flutter screen
   ```
2. **Direct Slash Commands (Optional):** Invoke a specific specialist directly when needed:
   ```text
   /dependency-mapper   # Build / update Graphify graph and run impact analysis
   /master-planner      # Plan and orchestrate a complex task via 3-tier delegation
   /modular-coder       # Implement target modules and create a local commit
   /flutter-specialist  # Run Flutter/Dart layered architecture and analysis flow
   /researcher          # Query NotebookLM notebooks with citations
   ```
3. **Documentation:** `doc-writer` runs only when you explicitly ask it to generate or update docs.

---

## Requirements

> [!IMPORTANT]
> **Graphify (`graphifyy[mcp]`) — Required:** Needed for the code knowledge graph and MCP server (`graphify.serve`):
> ```bash
> pip install "graphifyy[mcp]"
> ```
> The installer prompts to install it if missing, or installs automatically with `--install-graphify`.

> [!NOTE]
> **Flutter Specialist (for Flutter/Dart projects):**
> - **Antigravity:** Install the official **Flutter** plugin (`flutter_dart-mcp-server` and official Flutter/Dart skills) from the Agent Marketplace.
> - **Claude Code / OpenAI Codex:** **Flutter SDK (3.35+ / Dart 3.9+)** must be installed and the official **`dart mcp-server`** must be enabled.

- **NotebookLM Researcher (Optional):** To use the `researcher` agent, run `pip install notebooklm-mcp-cli && nlm login`.

---

## 8 Specialized Agents

| Agent | Role | Policy | Skill |
|---|---|---|---|
| `master-planner` | Main orchestrator enforcing 3-tier smart delegation | `auto` | `/master-planner` |
| `modular-coder` | Developer strictly scoped to target modules and interface contracts | `auto` | `/modular-coder` |
| `flutter-specialist` | Flutter/Dart layered architecture, static analysis, and hot-reload specialist | `auto` | `/flutter-specialist` |
| `dependency-mapper` | Official Graphify knowledge-graph builder and impact analyzer | `auto` | `/dependency-mapper` |
| `qa-tester` | Isolated test runner; never modifies production code | `auto` | — |
| `code-reviewer` | Read-only diff, API contract, and security auditor | `off` | — |
| `doc-writer` | Technical writer for README/API/CHANGELOG (explicit approval only) | `off` | — |
| `researcher` | Optional Google NotebookLM RAG researcher | `auto` | `/researcher` |

> Detailed roles, triggers, and tool boundaries for every agent: [docs/AGENTS.en.md](docs/AGENTS.en.md)

## 3-Tier Smart Delegation

| Tier | Threshold | Behavior |
|---|---|---|
| **1 — Direct Resolution** | $\le 2$ files **and** $\le 100$ changed lines, Q&A, bug fixes | No subagents spawned; the main agent edits directly and runs quick static analysis. |
| **2 — Modular Coding** | $3+$ files **or** $> 100$ lines for new features / refactoring | Delegates to `flutter-specialist` for Flutter/Dart projects, or `modular-coder` otherwise. |
| **3 — Independent Verification** | API contract changes, critical business/data logic, $4+$ files, or explicit review/test request | Runs `qa-tester` and `code-reviewer` in parallel. |

---

<details>
<summary>Advanced CLI Options and Uninstall</summary>

### `install.py` CLI Options

| Flag | Default | Description |
|---|---|---|
| `--target {antigravity,claude,codex,all}` | Interactive / `all` | Target platform(s) to install or uninstall. |
| `--scope {global,project}` | `global` | Install into user home (`global`) or project directory (`project`). |
| `--project-dir <path>` | Current directory | Target project root when using `--scope project`. |
| `--python <path>` | Active Python | Python executable written into MCP server and hook commands. |
| `--install-graphify` | Off | Automatically installs `graphifyy[mcp]` if missing. |
| `--skip-deps-check` | Off | Skips dependency checks and post-install notices. |
| `--non-interactive` | Off | Runs without waiting for user prompts. |
| `--uninstall` | Off | Removes `agy-dev-team` components from selected target(s). |

### Project-Scoped Installation & Uninstall

```bash
# Project-scoped installation (.gemini / .claude / .codex)
python install.py --target all --scope project --project-dir /path/to/project --non-interactive

# Clean global uninstall from all platforms
python install.py --target all --uninstall --non-interactive

# Project-scoped uninstall from a single platform
python install.py --target claude --scope project --project-dir /path/to/project --uninstall
```

See [docs/AGENTS.en.md](docs/AGENTS.en.md) for the full agent guide, [docs/PLATFORMS.en.md](docs/PLATFORMS.en.md) for generated file paths, frontmatter/TOML/JSON conversion schemas, and idempotent merge markers, and [CHANGELOG.md](CHANGELOG.md) for release notes.

</details>
