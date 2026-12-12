🌐 **Türkçe** | [English](PLATFORMS.en.md)

# Platform Dönüşüm ve Kurulum Referansı (`docs/PLATFORMS.md`)

`install.py` betiği `bundle/` altındaki tek kaynak tanımlarını **Antigravity**, **Claude Code** ve **OpenAI Codex CLI** biçimlerine standart Python kütüphaneleriyle (sıfır harici bağımlılık) dönüştürür.

---

## 1. Platformlara Göre Üretilen Dosya Yolları

| Platform | Kapsam | Kurulan / Güncellenen Dosya Yolları |
|---|---|---|
| **Antigravity** | `global` | `~/.gemini/config/plugins/agy-dev-team/` altında `plugin.json`, `agents/*.md`, `skills/*/SKILL.md`, `rules/`, `scripts/detect_flutter_project.py`, `hooks.json`, `mcp_config.json` |
| **Antigravity** | `project` | `<project-dir>/.gemini/plugins/agy-dev-team/` altında aynı yapı |
| **Claude Code** | `global` | `~/.claude/agents/*.md`, `~/.claude/skills/*/SKILL.md`, `~/.claude/CLAUDE.md`, `~/.claude/settings.json` |
| **Claude Code** | `project` | `<project-dir>/.claude/agents/*.md`, `<project-dir>/.claude/skills/*/SKILL.md`, `<project-dir>/CLAUDE.md`, `<project-dir>/.claude/settings.json` |
| **OpenAI Codex** | `global` | `~/.codex/agents/*.toml`, `~/.codex/skills/*/SKILL.md`, `~/.codex/AGENTS.md`, `~/.codex/config.toml` |
| **OpenAI Codex** | `project` | `<project-dir>/.codex/agents/*.toml`, `<project-dir>/.agents/skills/*/SKILL.md`, `<project-dir>/AGENTS.md`, `<project-dir>/.codex/config.toml` |

---

## 2. Frontmatter, TOML ve JSON Dönüşüm Şeması

### Kaynak Format (`bundle/agents/*.md`)
Her ajan dosyası YAML frontmatter (`name`, `description`, `mainAgent`, `subagent`, `model`, `commandExecutionPolicy`, `tools`) ve Markdown talimat gövdesinden oluşur.

### Antigravity (`mcp_config.json` ve `hooks.json`)
- Ajanlar, skill'ler, kurallar ve `scripts/detect_flutter_project.py` doğrudan kopyalanır.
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
- `hooks.json`: `flutter-auto-detect` -> `SessionStart` olayında `detect_flutter_project.py` betiğini 5 saniye zaman aşımıyla çalıştırır.

### Claude Code (`convert_agent_to_claude`)
- `description` başındaki `[Zorunlu Model: ...]` ön eki temizlenir; çift tırnaklar tek tırnağa çevrilir.
- **Model eşlemesi:** `master-planner`, `modular-coder`, `flutter-specialist` -> `sonnet`; diğer 5 ajan -> `haiku`.
- **Araç eşlemesi (`CLAUDE_TOOL_MAP`):**
  - `read_file` / `view_file` -> `Read`
  - `write_file` -> `Write`
  - `edit_file` -> `Edit`
  - `grep_search` -> `Grep`
  - `find_by_name` -> `Glob`
  - `run_command` -> `Bash`
  - `search_web` -> `WebSearch`
  - `read_url_content` -> `WebFetch`
- **Yetki kısıtı:** `commandExecutionPolicy: "off"` olan ajanlara `disallowedTools` altında `Bash` eklenir; `code-reviewer` için ayrıca `Write` ve `Edit` eklenir.
- **`settings.json`:** Mevcut tüm üst düzey ayarlar ve `mcpServers` içindeki diğer sunucular korunur; yalnızca `mcpServers.graphify` eklenir veya güncellenir.

### OpenAI Codex (`convert_agent_to_codex_toml`)
- Her `.md` ajan dosyası `.toml` dosyasına dönüştürülür:
  ```toml
  name = "<name>"
  description = "<temizlenmiş description>"
  sandbox_mode = "read-only | workspace-write"
  instructions = """
  <Markdown gövdesi>
  """
  ```
- `commandExecutionPolicy: "off"` olan ajanlar (`code-reviewer`, `doc-writer`) `sandbox_mode = "read-only"`, diğerleri `sandbox_mode = "workspace-write"` alır.
- **`config.toml`:** `[mcp_servers.graphify]` ve `[mcp_servers.graphify.env]` tabloları işaretçi bloğu içinde yazılır.

### Birleşik Kurallar (`build_combined_rules_md`)
Claude Code (`CLAUDE.md`) ve OpenAI Codex (`AGENTS.md`) için `bundle/rules/AGENTS.md` ile frontmatter'ı temizlenmiş `bundle/rules/flutter-auto-routing.md` dosyası `---` ayıracıyla birleştirilerek yazılır.

---

## 3. Idempotent Merge ve Kaldırma İşaretçileri

Kurulum betiği mevcut kullanıcı yapılandırmalarını ezmez; yalnızca kendi işaretlediği blokları oluşturur veya günceller:

| Hedef Dosya | Başlangıç İşaretçisi | Bitiş İşaretçisi |
|---|---|---|
| `CLAUDE.md`, `AGENTS.md` | `<!-- AGY-DEV-TEAM:START -->` | `<!-- AGY-DEV-TEAM:END -->` |
| `config.toml` | `# AGY-DEV-TEAM:MCP:START` | `# AGY-DEV-TEAM:MCP:END` |

- **Yeniden kurulum:** Aynı işaretçi aralığı bulunduğu için içerik yer değiştirmeden güncellenir (idempotent).
- **Kaldırma (`--uninstall`):**
  - Antigravity eklenti klasörü tamamen silinir.
  - Claude Code ve Codex altında yalnızca `bundle/agents` ile `bundle/skills` içindeki bileşenler silinir.
  - `CLAUDE.md`, `AGENTS.md` ve `config.toml` içindeki işaretli bloklar temizlenir; kullanıcının kendi satırları korunur.
  - `settings.json` içinden yalnızca `mcpServers.graphify` kaydı kaldırılır.

---

## 4. `install.py` CLI Referansı

Platform sarmalayıcıları (`.\install.ps1` ve `./install.sh`) aldıkları tüm argümanları doğrudan `install.py` betiğine iletir.

```text
python install.py [SEÇENEKLER]
```

| Bayrak | Tip / Değerler | Varsayılan | İşlev |
|---|---|---|---|
| `--target` | `antigravity`, `claude`, `codex`, `all` | İnteraktif seçim (TTY yoksa `all`) | Hedef platform(lar)ı belirler. |
| `--scope` | `global`, `project` | `global` | Kurulum/kaldırma kapsamını seçer. |
| `--project-dir` | Dizin yolu | Geçerli çalışma dizini | `--scope project` için proje kökünü ayarlar. |
| `--python` | Yürütülebilir yolu | `sys.executable` | MCP ve hook komutlarına yazılacak Python yolunu belirler. |
| `--install-graphify` | Bayrak | `False` | `graphifyy` eksikse sormadan `pip install graphifyy` çalıştırır. |
| `--skip-deps-check` | Bayrak | `False` | Bağımlılık denetimini ve kurulum sonrası bildirimleri atlar. |
| `--non-interactive` | Bayrak | `False` | İnteraktif istemleri devre dışı bırakır. |
| `--uninstall` | Bayrak | `False` | Seçilen hedef ve kapsamdaki `agy-dev-team` kurulumunu kaldırır. |

### Örnek Komutlar

```bash
# 1. Yalnızca Claude Code için proje kapsamlı kurulum
python install.py --target claude --scope project --project-dir . --non-interactive

# 2. Özel Python sanal ortamıyla tüm platformlara kurulum
python install.py --target all --python /path/to/venv/bin/python --install-graphify --non-interactive

# 3. OpenAI Codex kurulumunu bağımlılık denetlemeden kaldırma
python install.py --target codex --uninstall --non-interactive
```
