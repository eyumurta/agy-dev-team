#!/usr/bin/env python3
"""Antigravity Dev Team — Çoklu Platform Kurulum Sihirbazı (Antigravity, Claude Code, OpenAI Codex)."""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

if sys.platform == "win32":
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        if hasattr(sys.stderr, "reconfigure"):
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

REPO_ROOT = Path(__file__).resolve().parent
BUNDLE_DIR = REPO_ROOT / "bundle"
PLUGIN_NAME = "agy-dev-team"
GRAPHIFY_PIP_SPEC = "graphifyy[mcp]"
GRAPHIFY_REQUIRED_MODULES = ("graphify", "graphify.serve", "mcp", "mcp.server", "mcp.server.stdio")

MD_START = "<!-- AGY-DEV-TEAM:START -->"
MD_END = "<!-- AGY-DEV-TEAM:END -->"
TOML_START = "# AGY-DEV-TEAM:MCP:START"
TOML_END = "# AGY-DEV-TEAM:MCP:END"

CLAUDE_TOOL_MAP = {
    "read_file": "Read",
    "view_file": "Read",
    "write_file": "Write",
    "edit_file": "Edit",
    "grep_search": "Grep",
    "find_by_name": "Glob",
    "run_command": "Bash",
    "search_web": "WebSearch",
    "read_url_content": "WebFetch",
}


def get_home_dir() -> Path:
    if os.name == "nt":
        env_home = os.environ.get("USERPROFILE") or os.environ.get("HOME")
        if env_home:
            return Path(env_home)
    else:
        env_home = os.environ.get("HOME")
        if env_home:
            return Path(env_home)
    return Path.home()


def parse_frontmatter(text: str) -> tuple[dict[str, object], str]:
    """Basit YAML frontmatter ayrıştırıcı (standart kütüphane, sıfır bağımlılık)."""
    if not text.startswith("---"):
        return {}, text
    parts = re.split(r"(?m)^---\s*$", text, maxsplit=2)
    if len(parts) < 3:
        return {}, text
    raw_meta, body = parts[1].strip(), parts[2].lstrip("\r\n")
    meta: dict[str, object] = {}
    current_list_key: str | None = None
    for line in raw_meta.splitlines():
        if not line.strip():
            continue
        list_match = re.match(r"^\s*-\s+(.+)$", line)
        if list_match and current_list_key:
            val = list_match.group(1).strip().strip('"').strip("'")
            meta.setdefault(current_list_key, [])
            if isinstance(meta[current_list_key], list):
                meta[current_list_key].append(val)
            continue
        kv_match = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", line)
        if kv_match:
            key, val = kv_match.group(1), kv_match.group(2).strip()
            if val == "":
                current_list_key = key
                meta[key] = []
            else:
                current_list_key = None
                cleaned = val.strip('"').strip("'")
                if cleaned.lower() == "true":
                    meta[key] = True
                elif cleaned.lower() == "false":
                    meta[key] = False
                else:
                    meta[key] = cleaned
    return meta, body


def merge_marked_block(existing: str, block_content: str, start_marker: str, end_marker: str) -> str:
    wrapped = f"{start_marker}\n{block_content.strip()}\n{end_marker}"
    pattern = re.compile(
        re.escape(start_marker) + r".*?" + re.escape(end_marker),
        flags=re.DOTALL,
    )
    if pattern.search(existing):
        return pattern.sub(lambda _: wrapped, existing)
    if existing.strip():
        return existing.rstrip() + "\n\n" + wrapped + "\n"
    return wrapped + "\n"


def remove_marked_block(existing: str, start_marker: str, end_marker: str) -> str:
    pattern = re.compile(
        r"\n*" + re.escape(start_marker) + r".*?" + re.escape(end_marker) + r"\n*",
        flags=re.DOTALL,
    )
    cleaned = pattern.sub("\n\n", existing).strip()
    return (cleaned + "\n") if cleaned else ""


def quote_cmd_path(path_str: str) -> str:
    if " " in path_str:
        return f'"{path_str}"'
    return path_str


def toml_escape_basic(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def toml_multiline(value: str) -> str:
    safe = value.replace("\\", "\\\\").replace('"""', '\\"\\"\\"')
    return f'"""\n{safe.strip()}\n"""'


def _venv_python_path(venv_dir: Path) -> Path:
    if os.name == "nt":
        return venv_dir / "Scripts" / "python.exe"
    return venv_dir / "bin" / "python"


def _venv_bin_path(venv_dir: Path, name: str) -> Path:
    if os.name == "nt":
        return venv_dir / "Scripts" / f"{name}.exe"
    return venv_dir / "bin" / name


def _get_managed_venv_dir(home: Path) -> Path:
    return home / ".local" / "share" / PLUGIN_NAME / "venv"


def _python_has_modules(python_exe: str, module_names: tuple[str, ...]) -> bool:
    try:
        if os.path.normcase(os.path.abspath(python_exe)) == os.path.normcase(os.path.abspath(sys.executable)):
            for module_name in module_names:
                try:
                    if importlib.util.find_spec(module_name) is None:
                        return False
                except ModuleNotFoundError:
                    return False
            return True
    except Exception:
        pass
    check_code = (
        "import importlib.util, sys; "
        f"sys.exit(0 if all(importlib.util.find_spec(m) is not None for m in {list(module_names)!r}) else 1)"
    )
    try:
        proc = subprocess.run(
            [python_exe, "-c", check_code],
            capture_output=True,
            timeout=10,
            check=False,
        )
        return proc.returncode == 0
    except Exception:
        return False


def _python_has_module(python_exe: str, module_name: str) -> bool:
    return _python_has_modules(python_exe, (module_name,))


def _python_has_graphify_mcp(python_exe: str) -> bool:
    return _python_has_modules(python_exe, GRAPHIFY_REQUIRED_MODULES)


def _python_from_cli_shebang(cli_path: str) -> str | None:
    try:
        first_line = Path(cli_path).read_bytes().splitlines()[0].decode("utf-8", errors="ignore").strip()
        if first_line.startswith("#!"):
            cand = first_line[2:].strip().split()[0]
            if cand and Path(cand).is_file() and _python_has_graphify_mcp(cand):
                return cand
    except Exception:
        pass
    return None


def _find_graphify_python(home: Path, preferred_python: str) -> str | None:
    if _python_has_graphify_mcp(preferred_python):
        return preferred_python

    managed_py = _venv_python_path(_get_managed_venv_dir(home))
    if managed_py.is_file() and _python_has_graphify_mcp(str(managed_py)):
        return str(managed_py)

    for tool_root in (
        home / ".local" / "share" / "uv" / "tools",
        home / ".local" / "share" / "pipx" / "venvs",
        home / ".local" / "pipx" / "venvs",
    ):
        tool_py = _venv_python_path(tool_root / "graphifyy")
        if tool_py.is_file() and _python_has_graphify_mcp(str(tool_py)):
            return str(tool_py)

    cli_path = shutil.which("graphify")
    if cli_path:
        shebang_py = _python_from_cli_shebang(cli_path)
        if shebang_py:
            return shebang_py
    return None


def _link_graphify_cli(home: Path, venv_dir: Path) -> None:
    if os.name == "nt":
        return
    src = _venv_bin_path(venv_dir, "graphify")
    if not src.is_file():
        return
    local_bin = home / ".local" / "bin"
    try:
        local_bin.mkdir(parents=True, exist_ok=True)
        dst = local_bin / "graphify"
        if dst.is_symlink() or dst.exists():
            if dst.is_symlink():
                dst.unlink()
            else:
                return
        dst.symlink_to(src)
    except Exception:
        pass


def _install_graphify_isolated(home: Path, base_python: str) -> str | None:
    """PEP 668 / Arch / CachyOS / Debian uyumlu izole Graphify (MCP dahil) kurulumu."""
    venv_dir = _get_managed_venv_dir(home)
    venv_py = _venv_python_path(venv_dir)
    venv_dir.parent.mkdir(parents=True, exist_ok=True)
    if venv_dir.exists() and not venv_py.is_file():
        shutil.rmtree(venv_dir, ignore_errors=True)

    # 1. uv mevcutsa (en hızlı ve sistem pip'ine bağımlı değil)
    uv_bin = shutil.which("uv")
    if uv_bin:
        print(f"-> Graphify ({GRAPHIFY_PIP_SPEC}) izole ortama kuruluyor (uv -> {venv_dir})...")
        ok_venv = venv_py.is_file()
        if not ok_venv:
            p1 = subprocess.run([uv_bin, "venv", str(venv_dir)], check=False)
            ok_venv = p1.returncode == 0 and venv_py.is_file()
        if ok_venv:
            p2 = subprocess.run([uv_bin, "pip", "install", "--python", str(venv_py), GRAPHIFY_PIP_SPEC], check=False)
            if p2.returncode == 0 and _python_has_graphify_mcp(str(venv_py)):
                _link_graphify_cli(home, venv_dir)
                return str(venv_py)
        shutil.rmtree(venv_dir, ignore_errors=True)

    # 2. Standart python -m venv (PEP 668 externally-managed-environment hatasına takılmaz)
    print(f"-> Graphify ({GRAPHIFY_PIP_SPEC}) izole sanal ortama kuruluyor (venv -> {venv_dir})...")
    if venv_dir.exists() and not _python_has_module(str(venv_py), "pip"):
        shutil.rmtree(venv_dir, ignore_errors=True)
    ok_venv = venv_py.is_file()
    if not ok_venv:
        p_venv = subprocess.run([base_python, "-m", "venv", str(venv_dir)], check=False)
        ok_venv = p_venv.returncode == 0 and venv_py.is_file()
    if ok_venv:
        p_pip = subprocess.run([str(venv_py), "-m", "pip", "install", GRAPHIFY_PIP_SPEC], check=False)
        if p_pip.returncode == 0 and _python_has_graphify_mcp(str(venv_py)):
            _link_graphify_cli(home, venv_dir)
            return str(venv_py)

    # 3. pipx mevcutsa
    pipx_bin = shutil.which("pipx")
    if pipx_bin:
        print(f'-> Graphify pipx ile kuruluyor (pipx install --force "{GRAPHIFY_PIP_SPEC}")...')
        p_pipx = subprocess.run([pipx_bin, "install", "--force", GRAPHIFY_PIP_SPEC], check=False)
        if p_pipx.returncode == 0:
            found = _find_graphify_python(home, base_python)
            if found:
                return found

    # 4. Son çare: standart pip install --user
    p_user = subprocess.run([base_python, "-m", "pip", "install", "--user", GRAPHIFY_PIP_SPEC], check=False)
    if p_user.returncode == 0 and _python_has_graphify_mcp(base_python):
        return base_python

    return None


def _print_graphify_manual_hint() -> None:
    print("  [UYARI] Otomatik Graphify kurulumu başarısız oldu (sistemde pip/venv kısıtı veya PEP 668 olabilir).")
    if sys.platform.startswith("linux"):
        print(f'  • Arch / CachyOS : sudo pacman -S uv && uv tool install "{GRAPHIFY_PIP_SPEC}"')
        print(f'                     veya: sudo pacman -S python-pipx && pipx install "{GRAPHIFY_PIP_SPEC}"')
        print("  • Debian / Ubuntu: sudo apt install python3-venv python3-pip && python3 install.py --install-graphify")
        print("  • Fedora         : sudo dnf install python3-pip && python3 install.py --install-graphify")
    else:
        print(f'  • Manuel kurulum : pip install "{GRAPHIFY_PIP_SPEC}"  (veya: uv tool install "{GRAPHIFY_PIP_SPEC}")')


def check_dependencies(
    home: Path,
    interactive: bool,
    auto_install_graphify: bool,
    base_python: str,
) -> dict[str, object]:
    """Graphify, Flutter/Dart ve opsiyonel NotebookLM bağımlılıklarını denetler."""
    graphify_python = _find_graphify_python(home, base_python)
    has_graphify = graphify_python is not None
    has_flutter_sdk = shutil.which("flutter") is not None
    has_dart_sdk = shutil.which("dart") is not None
    has_agy_flutter_plugin = (home / ".gemini" / "config" / "plugins" / "flutter").is_dir()
    has_notebooklm = _python_has_module(base_python, "notebooklm_tools")

    print("\n=== Önkoşul ve Bağımlılık Denetimi ===")
    print(f"  [{'OK' if has_graphify else 'EKSIK'}] Graphify ({GRAPHIFY_PIP_SPEC}) — kod bilgi grafı & MCP sunucusu")
    print(f"  [{'OK' if has_flutter_sdk else 'BILGI'}] Flutter SDK — flutter-specialist için")
    print(f"  [{'OK' if has_dart_sdk else 'BILGI'}] Dart SDK — dart analyze / dart mcp-server için")
    print(f"  [{'OK' if has_agy_flutter_plugin else 'BILGI'}] Antigravity Resmi Flutter Eklentisi (~/.gemini/config/plugins/flutter)")
    print(f"  [{'OK' if has_notebooklm else 'OPSIYONEL'}] NotebookLM CLI (notebooklm-mcp-cli) — researcher ajanı için")

    if not has_graphify:
        should_install = auto_install_graphify
        if not should_install and interactive:
            ans = input(f"\n[!] Graphify ({GRAPHIFY_PIP_SPEC}) veya MCP bağımlılığı eksik. İzole sanal ortama otomatik kurulsun mu? [E/h]: ").strip().lower()
            should_install = ans in ("", "e", "evet", "y", "yes")
        if should_install:
            installed_py = _install_graphify_isolated(home, base_python)
            if installed_py:
                graphify_python = installed_py
                has_graphify = True
                print(f"  [OK] Graphify başarıyla kuruldu ({installed_py}).")
            else:
                _print_graphify_manual_hint()

    return {
        "graphify": has_graphify,
        "graphify_python": graphify_python,
        "flutter_sdk": has_flutter_sdk,
        "dart_sdk": has_dart_sdk,
        "agy_flutter_plugin": has_agy_flutter_plugin,
        "notebooklm": has_notebooklm,
    }


def build_combined_rules_md() -> str:
    agents_md = (BUNDLE_DIR / "rules" / "AGENTS.md").read_text(encoding="utf-8").strip()
    flutter_raw = (BUNDLE_DIR / "rules" / "flutter-auto-routing.md").read_text(encoding="utf-8")
    _, flutter_body = parse_frontmatter(flutter_raw)
    return f"{agents_md}\n\n---\n\n{flutter_body.strip()}"


def _clean_dir_contents(directory: Path) -> None:
    if not directory.exists():
        return
    for child in list(directory.iterdir()):
        try:
            if child.is_dir() and not child.is_symlink():
                shutil.rmtree(child)
            else:
                child.unlink()
        except PermissionError:
            if child.is_dir():
                _clean_dir_contents(child)


def install_antigravity(home: Path, scope: str, project_dir: Path, python_exe: str) -> Path:
    if scope == "project":
        dest = project_dir / ".gemini" / "plugins" / PLUGIN_NAME
    else:
        dest = home / ".gemini" / "config" / "plugins" / PLUGIN_NAME

    dest.mkdir(parents=True, exist_ok=True)
    _clean_dir_contents(dest)

    shutil.copy2(BUNDLE_DIR / "plugin.json", dest / "plugin.json")
    for sub in ("agents", "skills", "rules", "scripts"):
        shutil.copytree(BUNDLE_DIR / sub, dest / sub, dirs_exist_ok=True)

    mcp_config = {
        "mcpServers": {
            "graphify": {
                "command": python_exe,
                "args": ["-u", "-m", "graphify.serve"],
                "env": {
                    "PYTHONIOENCODING": "utf-8",
                    "PYTHONUTF8": "1",
                },
            }
        }
    }
    (dest / "mcp_config.json").write_text(
        json.dumps(mcp_config, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    detect_script = str(dest / "scripts" / "detect_flutter_project.py")
    hooks_config = {
        "flutter-auto-detect": {
            "SessionStart": [
                {
                    "type": "command",
                    "command": f"{quote_cmd_path(python_exe)} {quote_cmd_path(detect_script)}",
                    "timeout": 5,
                }
            ]
        }
    }
    (dest / "hooks.json").write_text(
        json.dumps(hooks_config, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return dest


def uninstall_antigravity(home: Path, scope: str, project_dir: Path) -> None:
    dest = (project_dir / ".gemini" / "plugins" / PLUGIN_NAME) if scope == "project" else (home / ".gemini" / "config" / "plugins" / PLUGIN_NAME)
    if dest.exists():
        shutil.rmtree(dest)
        print(f"  [SILINDI] Antigravity eklentisi: {dest}")


def convert_agent_to_claude(md_text: str) -> str:
    meta, body = parse_frontmatter(md_text)
    name = str(meta.get("name", "agent"))
    raw_desc = str(meta.get("description", ""))
    desc = re.sub(r"^\[Zorunlu Model:[^\]]+\]\s*", "", raw_desc).strip()
    policy = str(meta.get("commandExecutionPolicy", "auto"))

    claude_model = "sonnet" if name in ("master-planner", "modular-coder", "flutter-specialist") else "haiku"
    raw_tools = meta.get("tools")
    mapped_tools: list[str] = []
    if isinstance(raw_tools, list):
        for t in raw_tools:
            mapped = CLAUDE_TOOL_MAP.get(str(t))
            if mapped and mapped not in mapped_tools:
                mapped_tools.append(mapped)

    lines = [
        "---",
        f"name: {name}",
        f'description: "{desc.replace(chr(34), chr(39))}"',
        f"model: {claude_model}",
    ]
    if mapped_tools:
        lines.append("tools:")
        for t in mapped_tools:
            lines.append(f"  - {t}")
    if policy == "off":
        lines.append("disallowedTools:")
        lines.append("  - Bash")
        if name == "code-reviewer":
            lines.append("  - Write")
            lines.append("  - Edit")
    lines.append("---")
    return "\n".join(lines) + "\n\n" + body.strip() + "\n"


def install_claude(home: Path, scope: str, project_dir: Path, python_exe: str) -> Path:
    base = (project_dir / ".claude") if scope == "project" else (home / ".claude")
    agents_dir = base / "agents"
    skills_dir = base / "skills"
    agents_dir.mkdir(parents=True, exist_ok=True)
    skills_dir.mkdir(parents=True, exist_ok=True)

    for agent_file in sorted((BUNDLE_DIR / "agents").glob("*.md")):
        converted = convert_agent_to_claude(agent_file.read_text(encoding="utf-8"))
        (agents_dir / agent_file.name).write_text(converted, encoding="utf-8")

    for skill_dir in sorted((BUNDLE_DIR / "skills").iterdir()):
        if skill_dir.is_dir():
            target_skill = skills_dir / skill_dir.name
            if target_skill.exists():
                shutil.rmtree(target_skill)
            shutil.copytree(skill_dir, target_skill)

    claude_md = (project_dir / "CLAUDE.md") if scope == "project" else (base / "CLAUDE.md")
    existing_md = claude_md.read_text(encoding="utf-8") if claude_md.exists() else ""
    merged_md = merge_marked_block(existing_md, build_combined_rules_md(), MD_START, MD_END)
    claude_md.write_text(merged_md, encoding="utf-8")

    settings_path = base / "settings.json"
    settings: dict[str, object] = {}
    if settings_path.exists():
        try:
            settings = json.loads(settings_path.read_text(encoding="utf-8"))
        except Exception:
            settings = {}
    mcp_servers = settings.get("mcpServers")
    if not isinstance(mcp_servers, dict):
        mcp_servers = {}
        settings["mcpServers"] = mcp_servers
    mcp_servers["graphify"] = {
        "command": python_exe,
        "args": ["-u", "-m", "graphify.serve"],
        "env": {
            "PYTHONIOENCODING": "utf-8",
            "PYTHONUTF8": "1",
        },
    }
    settings_path.write_text(json.dumps(settings, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return base


def uninstall_claude(home: Path, scope: str, project_dir: Path) -> None:
    base = (project_dir / ".claude") if scope == "project" else (home / ".claude")
    for agent_file in (BUNDLE_DIR / "agents").glob("*.md"):
        target = base / "agents" / agent_file.name
        if target.exists():
            target.unlink()
    for skill_dir in (BUNDLE_DIR / "skills").iterdir():
        if skill_dir.is_dir():
            target = base / "skills" / skill_dir.name
            if target.exists():
                shutil.rmtree(target)
    claude_md = (project_dir / "CLAUDE.md") if scope == "project" else (base / "CLAUDE.md")
    if claude_md.exists():
        cleaned = remove_marked_block(claude_md.read_text(encoding="utf-8"), MD_START, MD_END)
        claude_md.write_text(cleaned, encoding="utf-8")
    settings_path = base / "settings.json"
    if settings_path.exists():
        try:
            settings = json.loads(settings_path.read_text(encoding="utf-8"))
            if isinstance(settings.get("mcpServers"), dict) and "graphify" in settings["mcpServers"]:
                del settings["mcpServers"]["graphify"]
                settings_path.write_text(json.dumps(settings, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        except Exception:
            pass
    print(f"  [SILINDI] Claude Code bileşenleri temizlendi: {base}")


def convert_agent_to_codex_toml(md_text: str) -> str:
    meta, body = parse_frontmatter(md_text)
    name = str(meta.get("name", "agent"))
    raw_desc = str(meta.get("description", ""))
    desc = re.sub(r"^\[Zorunlu Model:[^\]]+\]\s*", "", raw_desc).strip()
    policy = str(meta.get("commandExecutionPolicy", "auto"))
    sandbox = "read-only" if policy == "off" else "workspace-write"

    return (
        f'name = "{toml_escape_basic(name)}"\n'
        f'description = "{toml_escape_basic(desc)}"\n'
        f'sandbox_mode = "{sandbox}"\n'
        f"instructions = {toml_multiline(body)}\n"
    )


def install_codex(home: Path, scope: str, project_dir: Path, python_exe: str) -> Path:
    base = (project_dir / ".codex") if scope == "project" else (home / ".codex")
    agents_dir = base / "agents"
    skills_dir = (project_dir / ".agents" / "skills") if scope == "project" else (base / "skills")
    agents_dir.mkdir(parents=True, exist_ok=True)
    skills_dir.mkdir(parents=True, exist_ok=True)

    for agent_file in sorted((BUNDLE_DIR / "agents").glob("*.md")):
        toml_text = convert_agent_to_codex_toml(agent_file.read_text(encoding="utf-8"))
        (agents_dir / f"{agent_file.stem}.toml").write_text(toml_text, encoding="utf-8")

    for skill_dir in sorted((BUNDLE_DIR / "skills").iterdir()):
        if skill_dir.is_dir():
            target_skill = skills_dir / skill_dir.name
            if target_skill.exists():
                shutil.rmtree(target_skill)
            shutil.copytree(skill_dir, target_skill)

    agents_md = (project_dir / "AGENTS.md") if scope == "project" else (base / "AGENTS.md")
    existing_md = agents_md.read_text(encoding="utf-8") if agents_md.exists() else ""
    merged_md = merge_marked_block(existing_md, build_combined_rules_md(), MD_START, MD_END)
    agents_md.write_text(merged_md, encoding="utf-8")

    config_toml = base / "config.toml"
    existing_toml = config_toml.read_text(encoding="utf-8") if config_toml.exists() else ""
    mcp_block = (
        "[mcp_servers.graphify]\n"
        f'command = "{toml_escape_basic(python_exe)}"\n'
        'args = ["-u", "-m", "graphify.serve"]\n'
        "\n"
        "[mcp_servers.graphify.env]\n"
        'PYTHONIOENCODING = "utf-8"\n'
        'PYTHONUTF8 = "1"'
    )
    merged_toml = merge_marked_block(existing_toml, mcp_block, TOML_START, TOML_END)
    config_toml.write_text(merged_toml, encoding="utf-8")
    return base


def uninstall_codex(home: Path, scope: str, project_dir: Path) -> None:
    base = (project_dir / ".codex") if scope == "project" else (home / ".codex")
    skills_dir = (project_dir / ".agents" / "skills") if scope == "project" else (base / "skills")
    for agent_file in (BUNDLE_DIR / "agents").glob("*.md"):
        target = base / "agents" / f"{agent_file.stem}.toml"
        if target.exists():
            target.unlink()
    for skill_dir in (BUNDLE_DIR / "skills").iterdir():
        if skill_dir.is_dir():
            target = skills_dir / skill_dir.name
            if target.exists():
                shutil.rmtree(target)
    agents_md = (project_dir / "AGENTS.md") if scope == "project" else (base / "AGENTS.md")
    if agents_md.exists():
        cleaned = remove_marked_block(agents_md.read_text(encoding="utf-8"), MD_START, MD_END)
        agents_md.write_text(cleaned, encoding="utf-8")
    config_toml = base / "config.toml"
    if config_toml.exists():
        cleaned = remove_marked_block(config_toml.read_text(encoding="utf-8"), TOML_START, TOML_END)
        config_toml.write_text(cleaned, encoding="utf-8")
    print(f"  [SILINDI] OpenAI Codex bileşenleri temizlendi: {base}")


def select_targets_interactive(home: Path) -> list[str]:
    detected = []
    if (home / ".gemini").exists():
        detected.append("antigravity")
    if (home / ".claude").exists():
        detected.append("claude")
    if (home / ".codex").exists():
        detected.append("codex")

    print("\nKurulum hedefini seçin:")
    print("  1) Antigravity" + (" (tespit edildi)" if "antigravity" in detected else ""))
    print("  2) Claude Code" + (" (tespit edildi)" if "claude" in detected else ""))
    print("  3) OpenAI Codex CLI" + (" (tespit edildi)" if "codex" in detected else ""))
    print("  4) Hepsi (Antigravity + Claude Code + OpenAI Codex)")
    choice = input("Seçiminiz [4]: ").strip() or "4"
    mapping = {
        "1": ["antigravity"],
        "2": ["claude"],
        "3": ["codex"],
        "4": ["antigravity", "claude", "codex"],
    }
    return mapping.get(choice, ["antigravity", "claude", "codex"])


def print_post_install_notices(targets: list[str], deps: dict[str, object]) -> None:
    print("\n" + "=" * 64)
    print("KURULUM SONRASI GEREKLİ / ÖNERİLEN BAĞIMLILIKLAR")
    print("=" * 64)

    if not deps.get("graphify", False):
        print(f"\n[ZORUNLU] Graphify ({GRAPHIFY_PIP_SPEC}) kurulumu:")
        _print_graphify_manual_hint()
    else:
        gpy = deps.get("graphify_python")
        suffix = f" ({gpy})" if gpy else ""
        print(f"\n[OK] Graphify ({GRAPHIFY_PIP_SPEC}) kurulu ve MCP sunucusu yapılandırıldı{suffix}.")

    print("\n[FLUTTER DEVELOPER BİLDİRİMİ] flutter-specialist kuralları kuruldu.")
    if "antigravity" in targets and not deps.get("agy_flutter_plugin", False):
        print("  • Antigravity için: Agent Marketplace üzerinden resmi 'Flutter' eklentisini")
        print("    (flutter_dart-mcp-server + resmi Flutter/Dart skill'leri) indirmeniz gerekir.")
    if any(t in targets for t in ("claude", "codex")):
        print("  • Claude Code / Codex için: Flutter SDK (3.35+ / Dart 3.9+) kurulu olmalı ve")
        print("    resmi Dart MCP sunucusu ('dart mcp-server') etkinleştirilmelidir.")
    if not deps.get("flutter_sdk", False):
        print("  • Flutter SDK sistem PATH'inde bulunamadı: https://docs.flutter.dev/get-started")

    if not deps.get("notebooklm", False):
        print("\n[OPSİYONEL] NotebookLM Researcher (researcher ajanı):")
        print("  Kullanmak isterseniz: pip install notebooklm-mcp-cli && nlm login")

    print("=" * 64)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Antigravity Dev Team — Antigravity, Claude Code ve OpenAI Codex kurulum aracı."
    )
    parser.add_argument(
        "--target",
        choices=["antigravity", "claude", "codex", "all"],
        default=None,
        help="Kurulum yapılacak platform (varsayılan: interaktif seçim veya --non-interactive modunda 'all').",
    )
    parser.add_argument(
        "--scope",
        choices=["global", "project"],
        default="global",
        help="Kurulum kapsamı: global (ev dizini) veya project (proje dizini).",
    )
    parser.add_argument(
        "--project-dir",
        default=os.getcwd(),
        help="--scope project kullanıldığında hedef proje dizini.",
    )
    parser.add_argument(
        "--python",
        default=None,
        help="MCP ve hook komutlarında kullanılacak Python yürütülebilir yolu (varsayılan: Graphify venv veya aktif Python).",
    )
    parser.add_argument(
        "--install-graphify",
        action="store_true",
        help=f'Graphify veya MCP bağımlılığı eksikse sormadan "{GRAPHIFY_PIP_SPEC}" kur.',
    )
    parser.add_argument(
        "--skip-deps-check",
        action="store_true",
        help="Bağımlılık denetimini atla.",
    )
    parser.add_argument(
        "--non-interactive",
        action="store_true",
        help="Kullanıcı girdisi beklemeden varsayılanlarla kur.",
    )
    parser.add_argument(
        "--uninstall",
        action="store_true",
        help="Kurulu agy-dev-team bileşenlerini seçilen platform(lar)dan kaldır.",
    )
    args = parser.parse_args(argv)

    if not BUNDLE_DIR.is_dir():
        print(f"HATA: bundle dizini bulunamadı: {BUNDLE_DIR}", file=sys.stderr)
        return 1

    home = get_home_dir()
    project_dir = Path(args.project_dir).resolve()
    interactive = not args.non_interactive and sys.stdin.isatty()

    if args.target is None:
        targets = select_targets_interactive(home) if interactive else ["antigravity", "claude", "codex"]
    elif args.target == "all":
        targets = ["antigravity", "claude", "codex"]
    else:
        targets = [args.target]

    if args.uninstall:
        print(f"\nAntigravity Dev Team kaldırılıyor ({', '.join(targets)})...")
        if "antigravity" in targets:
            uninstall_antigravity(home, args.scope, project_dir)
        if "claude" in targets:
            uninstall_claude(home, args.scope, project_dir)
        if "codex" in targets:
            uninstall_codex(home, args.scope, project_dir)
        print("Kaldırma tamamlandı.")
        return 0

    base_python = args.python or sys.executable
    deps: dict[str, object] = (
        {
            "graphify": True,
            "graphify_python": base_python,
            "flutter_sdk": True,
            "dart_sdk": True,
            "agy_flutter_plugin": True,
            "notebooklm": True,
        }
        if args.skip_deps_check
        else check_dependencies(home, interactive, args.install_graphify, base_python)
    )

    mcp_python = args.python or str(deps.get("graphify_python") or sys.executable)

    print(f"\nKurulum başlıyor (Kapsam: {args.scope}, Hedefler: {', '.join(targets)})...")
    if "antigravity" in targets:
        dest = install_antigravity(home, args.scope, project_dir, mcp_python)
        print(f"  [OK] Antigravity kuruldu -> {dest}")
    if "claude" in targets:
        dest = install_claude(home, args.scope, project_dir, mcp_python)
        print(f"  [OK] Claude Code kuruldu -> {dest}")
    if "codex" in targets:
        dest = install_codex(home, args.scope, project_dir, mcp_python)
        print(f"  [OK] OpenAI Codex kuruldu -> {dest}")

    if not args.skip_deps_check:
        print_post_install_notices(targets, deps)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
