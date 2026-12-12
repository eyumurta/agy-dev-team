import json
import os
import re
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
INSTALLER = REPO_ROOT / "install.py"
EXPECTED_AGENTS = {
    "master-planner",
    "modular-coder",
    "flutter-specialist",
    "dependency-mapper",
    "qa-tester",
    "code-reviewer",
    "doc-writer",
    "researcher",
}
EXPECTED_SKILLS = {
    "master-planner",
    "modular-coder",
    "flutter-specialist",
    "dependency-mapper",
    "researcher",
}


class InstallerTests(unittest.TestCase):
    def _run_installer(self, home_dir: Path, *extra_args: str) -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        env["HOME"] = str(home_dir)
        env["USERPROFILE"] = str(home_dir)
        return subprocess.run(
            [sys.executable, str(INSTALLER), *extra_args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            check=False,
        )

    def test_install_all_idempotent_and_uninstall(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            # Önceden mevcut kullanıcı ayarları oluşturalım (korunduğunu doğrulamak için)
            (home / ".claude").mkdir(parents=True)
            (home / ".claude" / "CLAUDE.md").write_text("# My Custom Claude Rules\n", encoding="utf-8")
            (home / ".claude" / "settings.json").write_text(
                json.dumps({"theme": "dark", "mcpServers": {"existing": {"command": "echo"}}}),
                encoding="utf-8",
            )
            (home / ".codex").mkdir(parents=True)
            (home / ".codex" / "AGENTS.md").write_text("# My Custom Codex Rules\n", encoding="utf-8")
            (home / ".codex" / "config.toml").write_text('model = "gpt-5"\n', encoding="utf-8")

            # 1. Kurulum
            res = self._run_installer(home, "--target", "all", "--non-interactive", "--skip-deps-check")
            self.assertEqual(res.returncode, 0, msg=res.stderr + "\n" + res.stdout)

            # 2. Tekrar kurulum (idempotency)
            res2 = self._run_installer(home, "--target", "all", "--non-interactive", "--skip-deps-check")
            self.assertEqual(res2.returncode, 0, msg=res2.stderr + "\n" + res2.stdout)

            # Antigravity doğrulaması
            agy_dir = home / ".gemini" / "config" / "plugins" / "agy-dev-team"
            self.assertTrue((agy_dir / "plugin.json").is_file())
            plugin_data = json.loads((agy_dir / "plugin.json").read_text(encoding="utf-8"))
            self.assertEqual(plugin_data["author"], "Muhammed Selim Erkühük")
            self.assertEqual({p.stem for p in (agy_dir / "agents").glob("*.md")}, EXPECTED_AGENTS)
            self.assertEqual({p.name for p in (agy_dir / "skills").iterdir() if p.is_dir()}, EXPECTED_SKILLS)

            hooks_data = json.loads((agy_dir / "hooks.json").read_text(encoding="utf-8"))
            self.assertIn("flutter-auto-detect", hooks_data)
            self.assertNotIn("telegram-notify", hooks_data)

            mcp_data = json.loads((agy_dir / "mcp_config.json").read_text(encoding="utf-8"))
            self.assertIn("graphify", mcp_data["mcpServers"])

            # Claude Code doğrulaması
            claude_dir = home / ".claude"
            self.assertEqual({p.stem for p in (claude_dir / "agents").glob("*.md")}, EXPECTED_AGENTS)
            self.assertEqual({p.name for p in (claude_dir / "skills").iterdir() if p.is_dir()}, EXPECTED_SKILLS)
            claude_md = (claude_dir / "CLAUDE.md").read_text(encoding="utf-8")
            self.assertIn("# My Custom Claude Rules", claude_md)
            self.assertEqual(claude_md.count("<!-- AGY-DEV-TEAM:START -->"), 1)
            claude_settings = json.loads((claude_dir / "settings.json").read_text(encoding="utf-8"))
            self.assertEqual(claude_settings["theme"], "dark")
            self.assertIn("existing", claude_settings["mcpServers"])
            self.assertIn("graphify", claude_settings["mcpServers"])

            # OpenAI Codex doğrulaması
            codex_dir = home / ".codex"
            codex_agents = {p.stem for p in (codex_dir / "agents").glob("*.toml")}
            self.assertEqual(codex_agents, EXPECTED_AGENTS)
            for toml_file in (codex_dir / "agents").glob("*.toml"):
                parsed = tomllib.loads(toml_file.read_text(encoding="utf-8"))
                self.assertIn("name", parsed)
                self.assertIn("instructions", parsed)

            codex_md = (codex_dir / "AGENTS.md").read_text(encoding="utf-8")
            self.assertIn("# My Custom Codex Rules", codex_md)
            self.assertEqual(codex_md.count("<!-- AGY-DEV-TEAM:START -->"), 1)

            codex_cfg_raw = (codex_dir / "config.toml").read_text(encoding="utf-8")
            self.assertEqual(codex_cfg_raw.count("# AGY-DEV-TEAM:MCP:START"), 1)
            codex_cfg = tomllib.loads(codex_cfg_raw)
            self.assertEqual(codex_cfg["model"], "gpt-5")
            self.assertIn("graphify", codex_cfg["mcp_servers"])

            # 3. Kaldırma doğrulaması
            res_un = self._run_installer(home, "--target", "all", "--uninstall", "--non-interactive")
            self.assertEqual(res_un.returncode, 0, msg=res_un.stderr)
            self.assertFalse(agy_dir.exists())
            self.assertEqual(list((claude_dir / "agents").glob("*.md")), [])
            self.assertEqual(list((codex_dir / "agents").glob("*.toml")), [])
            self.assertNotIn("AGY-DEV-TEAM:START", (claude_dir / "CLAUDE.md").read_text(encoding="utf-8"))
            self.assertNotIn("AGY-DEV-TEAM:START", (codex_dir / "AGENTS.md").read_text(encoding="utf-8"))
            self.assertNotIn("graphify", json.loads((claude_dir / "settings.json").read_text(encoding="utf-8"))["mcpServers"])
            self.assertNotIn("mcp_servers", tomllib.loads((codex_dir / "config.toml").read_text(encoding="utf-8")))

    def test_zero_pii_and_removed_agents_in_repo(self) -> None:
        forbidden = re.compile(
            r"C:\\Users\\|/Users/|Espressif|anaconda3|bot\d{8,}:[A-Za-z0-9_-]{20,}|trend-scout|desktop-operator|notify_telegram|S7-1200|TELEGRAM_TOKEN",
            flags=re.IGNORECASE,
        )
        violations: list[str] = []
        skip_dirs = {".git", "__pycache__", ".cache", "graphify-out"}
        for path in REPO_ROOT.rglob("*"):
            if any(part in skip_dirs for part in path.parts) or not path.is_file():
                continue
            if path.resolve() == Path(__file__).resolve():
                continue
            try:
                content = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            for match in forbidden.finditer(content):
                violations.append(f"{path.relative_to(REPO_ROOT)}: {match.group(0)}")
        self.assertEqual(violations, [], msg=f"Yasaklı kalıntılar bulundu: {violations}")


if __name__ == "__main__":
    unittest.main()
