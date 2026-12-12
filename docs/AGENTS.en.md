🌐 [Türkçe](AGENTS.md) | **English**

# Agent Guide (`docs/AGENTS.en.md`)

Roles, trigger conditions, permissions/tool boundaries, and usage examples for all 8 agents in `agy-dev-team`.

---

## 1. `master-planner` (`/master-planner`)

- **What It Does:** Main orchestrator. Enforces 3-tier smart delegation, locates target files/symbols via Graphify on larger tasks, passes locked Interface Contracts to subagents, never assigns the same file to two parallel workers, and terminates open daemons on completion.
- **When It Triggers:** Active by default as the primary orchestrator or via `/master-planner`.
  - *Tier 1 ($\le 2$ files and $\le 100$ lines):* Resolves directly without spawning subagents.
  - *Tier 2 ($3+$ files or $> 100$ lines):* Delegates to `flutter-specialist` or `modular-coder`.
  - *Tier 3 (API contract changes, critical logic, $4+$ files, or explicit review/test request):* Generates `.cache/last_review.diff` and runs `qa-tester` + `code-reviewer` in parallel.
- **Permissions & Tool Boundaries:** Full read, write, edit, command execution (`auto`), subagent orchestration (`invoke_subagent`, `swarm`), web search, and Graphify MCP/CLI access.
- **Example Usage:** `/master-planner "Plan, implement, and verify the new user profile API and UI modularly"`

---

## 2. `modular-coder` (`/modular-coder`)

- **What It Does:** Implements clean, atomic code changes strictly adhering to the assigned target files, line ranges, and Interface Contract (endpoints, JSON keys, parameter schemas).
- **When It Triggers:** Tier 2 tasks ($3+$ files or $> 100$ lines) in non-Flutter projects, or directly via `/modular-coder`.
- **Permissions & Tool Boundaries:** Read/write/edit and command execution (`auto`). Uses `graphify query` / `explain` / `affected` for context, runs quick static checks on changed files only, refreshes the graph with `graphify update .`, and creates a **local Git commit** when `.git` exists (never pushes).
- **Example Usage:** `/modular-coder "Update the auth service endpoints according to the locked JSON schema"`

---

## 3. `flutter-specialist` (`/flutter-specialist`)

- **What It Does:** Develops Flutter and Dart features following layered architecture (`UI` / `Logic` / `Data`), official Flutter/Dart skills, static analysis (`dart analyze` / `analyze_files`), and hot-reload workflows on running apps.
- **When It Triggers:** Tier 2 tasks in projects with `flutter:` in `pubspec.yaml`, automatic routing on `**/*.dart` or `SessionStart` hook detection, or via `/flutter-specialist` (alongside `flutter_a11y_agent` for accessibility audits when available).
- **Permissions & Tool Boundaries:** Read/write/edit, command execution (`auto`), **Flutter/Dart MCP** (`roots`, `analyze_files`, `lsp`, `pub`, `dtd` -> `hot_reload` / `widget_inspector`), and Graphify CLI. Runs `dart analyze` + `graphify update .` and creates a **local Git commit** on code changes; never edits files or commits during read-only reviews.
- **Example Usage:** `/flutter-specialist "Fix the layout overflow on the settings screen and make it responsive"`

---

## 4. `dependency-mapper` (`/dependency-mapper`)

- **What It Does:** Builds and updates a local Tree-sitter code knowledge graph (`graphify-out/graph.json`) with zero LLM tokens (`graphify extract . --code-only` / `graphify update .`) and runs architecture/impact queries (`query`, `path`, `explain`, `affected`, `god-nodes`), returning concise summaries.
- **When It Triggers:** When `graphify-out/` does not yet exist, when architectural/impact mapping is needed, or via `/dependency-mapper`.
- **Permissions & Tool Boundaries:** Read/search files and execute `graphify` CLI (`auto`). Never writes or edits application files (no `write_file`/`edit_file`) and never commits; never dumps raw `graph.json` into chat.
- **Example Usage:** `/dependency-mapper "Build the project knowledge graph and summarize the most coupled modules"`

---

## 5. `qa-tester`

- **What It Does:** Runs targeted tests for modified modules in an isolated environment, redirects output to `.cache/qa_test.log`, and reports results in a compact summary card.
- **When It Triggers:** During Tier 3 independent verification (in parallel with `code-reviewer`) or upon explicit test execution requests.
- **Permissions & Tool Boundaries:** Can execute commands (`auto`) and write files, but **never modifies production code** (write access is strictly limited to `tests/` or `.cache/`). Uses isolated ports for live tests, cleans up spawned processes, and never commits.
- **Example Usage:** `Run isolated tests for the modified billing module and report .cache/qa_test.log`

---

## 6. `code-reviewer`

- **What It Does:** Audits `.cache/last_review.diff` and narrow surrounding lines ($\le 90$ lines around diff hunks) for API contract mismatches, missing Windows `encoding='utf-8'`, resource/process leaks, security issues, and logic bugs.
- **When It Triggers:** During Tier 3 independent verification (in parallel with `qa-tester`) or upon explicit code review requests.
- **Permissions & Tool Boundaries:** Strictly **read-only** (`commandExecutionPolicy: "off"`). Has only `read_file` and `send_message`; cannot run commands, write/edit files, or commit.
- **Example Usage:** `Audit the latest diff for API contract compliance, encoding, and security issues`

---

## 7. `doc-writer`

- **What It Does:** Writes concise, practical `README`, API reference, and `CHANGELOG` documentation using `graphify-out/graph.json` or source files as truth, updating only changed sections instead of rewriting from scratch.
- **When It Triggers:** **Only when the user explicitly requests or approves documentation.** Reports back without editing if approval is ambiguous.
- **Permissions & Tool Boundaries:** Limited to viewing, writing, and editing documentation files (`view_file`, `write_file`, `edit_file`). Command execution is disabled (`commandExecutionPolicy: "off"`); never touches source code or commits.
- **Example Usage:** `Update README.md and CHANGELOG.md with the latest release changes`

---

## 8. `researcher` (`/researcher`)

- **What It Does:** RAG researcher connected to Google NotebookLM via `notebooklm-mcp-cli` (`python -m notebooklm_tools.cli.main`). Queries notebooks without loading large PDFs or manuals into the LLM context window and returns concise, sourced findings.
- **When It Triggers:** When optional `notebooklm-mcp-cli` is installed and querying NotebookLM notebooks is requested, or via `/researcher`.
- **Permissions & Tool Boundaries:** Runs `python -m notebooklm_tools.cli.main` commands (`auto`). Never writes application code or commits; if unauthenticated, asks the user to run `login` rather than bypassing credentials.
- **Example Usage:** `/researcher "Query the architecture notebook in NotebookLM and summarize the auth flow"`
