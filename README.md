# Antigravity Dev Team (`agy-dev-team`)

Minimum token odaklı, **Graphify (Tree-sitter AST/MCP)** destekli çoklu-ajan yazılım geliştirme paketi.  
Tek bir kurulum sihirbazı ile **Antigravity**, **Claude Code** ve **OpenAI Codex CLI** üzerinde çalışır.

**Yazar:** Muhammed Selim Erkühük

---

## Dahil Edilen 8 Ajan

| Ajan | Görevi | Slash Komutu / Skill |
|---|---|---|
| `master-planner` | 3 kademeli delegasyon uygulayan ana orkestratör | `/master-planner` |
| `modular-coder` | Hedef modül ve arayüz sözleşmesine sadık geliştirici | `/modular-coder` |
| `flutter-specialist` | Flutter/Dart katmanlı mimari, analiz ve hot-reload uzmanı | `/flutter-specialist` |
| `dependency-mapper` | Resmi Graphify ile bilgi grafı oluşturma ve etki analizi | `/dependency-mapper` |
| `qa-tester` | Üretim koduna dokunmadan izole test koşucusu | — |
| `code-reviewer` | Salt okunur diff, API sözleşmesi ve güvenlik denetçisi | — |
| `doc-writer` | Yalnızca onay verildiğinde README/API/CHANGELOG yazarı | — |
| `researcher` | Opsiyonel Google NotebookLM RAG araştırmacısı | `/researcher` |

---

## Hızlı Kurulum

**Windows (PowerShell):**
```powershell
.\install.ps1
```

**macOS / Linux:**
```bash
chmod +x install.sh
./install.sh
```

**Doğrudan Python ile (tüm platformlar):**
```bash
# İnteraktif kurulum sihirbazı
python install.py

# Tek platforma hızlı kurulum
python install.py --target antigravity --non-interactive
python install.py --target claude --non-interactive
python install.py --target codex --non-interactive

# Hepsine birden kurulum
python install.py --target all --non-interactive

# Proje bazlı kurulum (.gemini / .claude / .codex)
python install.py --target all --scope project --project-dir /proje/yolu

# Kaldırma
python install.py --target all --uninstall
```

---

## Kurulum Öncesi / Sonrası Gereksinimler

Kurulum sihirbazı aşağıdaki bağımlılıkları otomatik kontrol eder ve eksik olanları bildirir:

1. **Graphify (`graphifyy`) — Zorunlu (Kod Bilgi Grafı & MCP):**
   ```bash
   pip install graphifyy
   ```
   Kurulum sırasında eksikse sihirbaz tek tuşla kurmayı teklif eder (veya `--install-graphify` bayrağıyla otomatik kurulur).

2. **Flutter Specialist Bağımlılıkları (Flutter projeleri için):**
   - **Antigravity:** Agent Marketplace üzerinden resmi **Flutter** eklentisini (`flutter_dart-mcp-server` ve resmi Flutter/Dart skill'leri) indirmeniz gerekir.
   - **Claude Code / OpenAI Codex:** Flutter SDK (3.35+ / Dart 3.9+) kurulu olmalı ve resmi Dart MCP sunucusu (`dart mcp-server`) etkinleştirilmelidir.

3. **NotebookLM Researcher (Opsiyonel):**
   `researcher` ajanını kullanmak isterseniz:
   ```bash
   pip install notebooklm-mcp-cli
   nlm login
   ```

---

## Platformlara Göre Kurulan Dosyalar

| Platform | Hedef Konum (Global) | Üretilen Yapı |
|---|---|---|
| **Antigravity** | `~/.gemini/config/plugins/agy-dev-team/` | `plugin.json`, `agents/`, `skills/`, `rules/`, `scripts/`, `hooks.json`, `mcp_config.json` |
| **Claude Code** | `~/.claude/` | `agents/*.md`, `skills/*/SKILL.md`, `CLAUDE.md` (güvenli merge), `settings.json` (`mcpServers.graphify`) |
| **OpenAI Codex** | `~/.codex/` | `agents/*.toml`, `skills/*/SKILL.md`, `AGENTS.md` (güvenli merge), `config.toml` (`[mcp_servers.graphify]`) |
