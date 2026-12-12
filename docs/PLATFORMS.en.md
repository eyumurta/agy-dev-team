🌐 [Türkçe](PLATFORMS.md) | **English**

# Platform Conversion and Installation Reference (`docs/PLATFORMS.en.md`)

`install.py` transforms the single-source definitions under `bundle/` into **Antigravity**, **Claude Code**, and **OpenAI Codex CLI** formats using only the Python standard library (zero external dependencies).

---

## 1. Generated File Paths by Platform

| Platform | Scope | Installed / Updated File Paths |
|---|---|---|
| **Antigravity** | `global` | Under `~/.gemini/config/plugins/agy-dev-team/`: `plugin.json`, `agents/*.md`, `skills/*/SKILL.md`, `rules/`, `scripts/detect_flutter_project.py`, `hooks.json`, `mcp_config.json` |
| **Antigravity** | `project` | Same layout under `<project-dir>/.gemini/plugins/agy-dev-team/` |
| **Claude Code** | `global` | `~/.claude/agents/*.md`, `~/.claude/skills/*/SKILL.md`, `~/.claude/CLAUDE.md`, `~/.claude/settings.json` |
| **Claude Code** | `project` | `<project-dir>/.claude/agents/*.md`, `<project-dir>/.claude/skills/*/SKILL.md`, `<project-dir>/CLAUDE.md`, `<project-dir>/.claude/settings.json` |
| **OpenAI Codex** | `global` | `~/.codex/agents/*.toml`, `~/.codex/skills/*/SKILL.md`, `~/.codex/AGENTS.md`, `~/.codex/config.toml` |
| **OpenAI Codex** | `project` | `<project-dir>/.codex/agents/*.toml`, `<project-dir>/.agents/skills/*/SKILL.md`, `<project-dir>/AGENTS.md`, `<project-dir>/.codex/config.toml` |

---

## 2. Frontmatter, TOML, and JSON Conversion Schema

### Source Format (`bundle/agents/*.md`)
Each agent file consists of YAML frontmatter (`name`, `description`, `mainAgent`, `subagent`, `model`, `commandExecutionPolicy`, `tools`) and a Markdown instruction body.

### Antigravity (`mcp_config.json` and `hooks.json`)
- Agents, skills, rules, and `scripts/detect_flutter_project.py` are copied directly.
- `mcp_config.json`:
  ```json
  {
    "mcpServers": {
      "graphify": {
        "command": "<--python>",
        "args": ["-u", "-m", "graphify.serve"],
        "env": { "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1" }
      }
    }
  }
  ```
- `hooks.json`: `flutter-auto-detect` runs `detect_flutter_project.py` on `SessionStart` with a 5-second timeout.

### Claude Code (`convert_agent_to_claude`)
- Strips the leading `[Zorunlu Model: ...]` prefix from `description` and converts double quotes to single quotes.
- **Model mapping:** `master-planner`, `modular-coder`, `flutter-specialist` -> `sonnet`; the remaining 5 agents -> `haiku`.
- **Tool mapping (`CLAUDE_TOOL_MAP`):**
  - `read_file` / `view_file` -> `Read`
  - `write_file` -> `Write`
  - `edit_file` -> `Edit`
  - `grep_search` -> `Grep`
  - `find_by_name` -> `Glob`
  - `run_command` -> `Bash`
  - `search_web` -> `WebSearch`
  - `read_url_content` -> `WebFetch`
- **Permission restrictions:** Agents with `commandExecutionPolicy: "off"` receive `disallowedTools: [Bash]`; `code-reviewer` also receives `Write` and `Edit`.
- **`settings.json`:** Preserves all existing top-level keys and other entries under `mcpServers`, adding or updating only `mcpServers.graphify`.

### OpenAI Codex (`convert_agent_to_codex_toml`)
- Converts each `.md` agent file into a `.toml` file:
  ```toml
  name = "<name>"
  description = "<cleaned description>"
  sandbox_mode = "read-only | workspace-write"
  instructions = """
  <Markdown body>
  """
  ```
- Agents with `commandExecutionPolicy: "off"` (`code-reviewer`, `doc-writer`) get `sandbox_mode = "read-only"`; all others get `sandbox_mode = "workspace-write"`.
- **`config.toml`:** Writes `[mcp_servers.graphify]` and `[mcp_servers.graphify.env]` inside the marked TOML block.

### Combined Rules (`build_combined_rules_md`)
For Claude Code (`CLAUDE.md`) and OpenAI Codex (`AGENTS.md`), `bundle/rules/AGENTS.md` and the body of `bundle/rules/flutter-auto-routing.md` (without frontmatter) are merged with a `---` separator.

---

## 3. Idempotent Merge and Uninstall Markers

The installer never overwrites existing user configurations; it only creates or updates its own marked sections:

| Target File | Start Marker | End Marker |
|---|---|---|
| `CLAUDE.md`, `AGENTS.md` | `<!-- AGY-DEV-TEAM:START -->` | `<!-- AGY-DEV-TEAM:END -->` |
| `config.toml` | `# AGY-DEV-TEAM:MCP:START` | `# AGY-DEV-TEAM:MCP:END` |

- **Re-installation:** Detects the existing marker range and replaces only that block in place (idempotent).
- **Uninstall (`--uninstall`):**
  - Removes the Antigravity plugin directory completely.
  - Under Claude Code and Codex, removes only the agent and skill files sourced from `bundle/agents` and `bundle/skills`.
  - Strips the marked blocks from `CLAUDE.md`, `AGENTS.md`, and `config.toml` while preserving user-defined content.
  - Removes only `mcpServers.graphify` from `settings.json`.

---

## 4. `install.py` CLI Reference

Platform wrappers (`.\install.ps1` and `./install.sh`) forward all arguments directly to `install.py`.

```text
python install.py [OPTIONS]
```

| Flag | Type / Values | Default | Purpose |
|---|---|---|---|
| `--target` | `antigravity`, `claude`, `codex`, `all` | Interactive selection (`all` if non-TTY) | Selects target platform(s). |
| `--scope` | `global`, `project` | `global` | Sets installation/uninstall scope. |
| `--project-dir` | Directory path | Current working directory | Sets project root for `--scope project`. |
| `--python` | Executable path | `sys.executable` | Python path written into MCP and hook commands. |
| `--install-graphify` | Flag | `False` | Runs `pip install graphifyy` automatically if missing. |
| `--skip-deps-check` | Flag | `False` | Skips dependency checks and post-install notices. |
| `--non-interactive` | Flag | `False` | Disables interactive prompts. |
| `--uninstall` | Flag | `False` | Removes `agy-dev-team` from the selected target(s) and scope. |

### Examples

```bash
# 1. Project-scoped installation for Claude Code only
python install.py --target claude --scope project --project-dir . --non-interactive

# 2. Install across all platforms using a custom Python virtualenv
python install.py --target all --python /path/to/venv/bin/python --install-graphify --non-interactive

# 3. Uninstall OpenAI Codex integration cleanly
python install.py --target codex --uninstall --non-interactive
```
