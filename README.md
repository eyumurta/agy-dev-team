# Antigravity Dev Team (`agy-dev-team`)

**Sürüm:** `2.0.0` · **Yazar:** Muhammed Selim Erkühük

Minimum token odaklı, **Graphify (`graphifyy` Tree-sitter AST/MCP)** destekli çoklu-ajan yazılım geliştirme paketi.  
Tek bir kurulum sihirbazı ile **Antigravity**, **Claude Code** ve **OpenAI Codex CLI** üzerinde `global` veya `project` kapsamında çalışır.

---

## 3 Kademeli Akıllı Delegasyon Özeti

Merkezi kurallar (`bundle/rules/AGENTS.md`) gereksiz alt ajan çağrılarını önlemek için görevleri üç kademede yönlendirir:

| Kademe | Eşik | Davranış |
|---|---|---|
| **Kademe 1 — Doğrudan Çözüm** | $\le 2$ dosya **ve** $\le 100$ satır değişiklik, soru-cevap, hata düzeltme | Alt ajan çağrılmaz; ana ajan doğrudan düzenler ve değişen dosyada hızlı statik analiz çalıştırır. |
| **Kademe 2 — Modüler Kodlama** | $3+$ dosya **veya** $> 100$ satır yeni özellik / refactor | Flutter/Dart projelerinde `flutter-specialist` (erişilebilirlik denetimlerinde varsa `flutter_a11y_agent`), diğer dillerde `modular-coder` görevlendirilir. |
| **Kademe 3 — Bağımsız Doğrulama** | API sözleşmesi değiştiğinde, kritik iş/veri katmanı yazıldığında, $4+$ dosya etkilendiğinde veya test/inceleme istendiğinde | `qa-tester` ve `code-reviewer` alt ajanları paralel başlatılır. |

- **Okuma Kuralı:** 1–6 dosya veya hedefli Graphify sorgusu ana ajan tarafından paralel araç çağrılarıyla okunur; $3+$ bağımsız modül taramasında salt-okunur araştırma alt ajanları paralel çalıştırılır.

---

## Dahil Edilen 8 Ajan

| Ajan | Görevi | Yetki / Mod | Slash Komutu / Skill |
|---|---|---|---|
| `master-planner` | 3 kademeli delegasyon uygulayan ana orkestratör | Ana ajan (`auto`) | `/master-planner` |
| `modular-coder` | Hedef modül ve arayüz sözleşmesine sadık geliştirici | Kodlayıcı (`auto`) | `/modular-coder` |
| `flutter-specialist` | Flutter/Dart katmanlı mimari, analiz ve hot-reload uzmanı | Kodlayıcı (`auto`) | `/flutter-specialist` |
| `dependency-mapper` | Resmi Graphify ile bilgi grafı oluşturma ve etki analizi | Alt ajan (`auto`) | `/dependency-mapper` |
| `qa-tester` | Üretim koduna dokunmadan izole test koşucusu | Alt ajan (`auto`) | — |
| `code-reviewer` | Salt okunur diff, API sözleşmesi ve güvenlik denetçisi | Salt okunur (`off`) | — |
| `doc-writer` | Yalnızca kullanıcı açıkça onayladığında README/API/CHANGELOG yazarı | Salt okunur CLI (`off`) | — |
| `researcher` | Opsiyonel Google NotebookLM RAG araştırmacısı | Alt ajan (`auto`) | `/researcher` |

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

**Doğrudan Python 3.9+ ile (tüm platformlar):**
```bash
# İnteraktif kurulum sihirbazı
python install.py

# Tek platforma katılımsız kurulum
python install.py --target antigravity --non-interactive
python install.py --target claude --non-interactive
python install.py --target codex --non-interactive

# Tüm platformlara kurulum (eksikse Graphify kurulumu dahil)
python install.py --target all --non-interactive --install-graphify

# Proje bazlı kurulum (.gemini / .claude / .codex)
python install.py --target all --scope project --project-dir /proje/yolu --non-interactive
```

### `install.py` CLI Parametreleri

| Parametre | Varsayılan | Açıklama |
|---|---|---|
| `--target {antigravity,claude,codex,all}` | İnteraktif / `all` | Kurulum veya kaldırma yapılacak hedef platform(lar). |
| `--scope {global,project}` | `global` | Ev dizinine (`global`) veya proje içine (`project`) kurulum. |
| `--project-dir <yol>` | Geçerli dizin | `--scope project` kullanıldığında hedef proje kökü. |
| `--python <yol>` | Aktif Python | MCP sunucusu ve hook komutlarına yazılacak Python yürütücüsü. |
| `--install-graphify` | Kapalı | `graphifyy` eksikse sormadan `pip install graphifyy` çalıştırır. |
| `--skip-deps-check` | Kapalı | Kurulum öncesi/sonrası bağımlılık denetimini atlar. |
| `--non-interactive` | Kapalı | Kullanıcı girdisi beklemeden varsayılan hedeflerle çalışır. |
| `--uninstall` | Kapalı | Seçilen platform(lar)dan `agy-dev-team` bileşenlerini temizler. |

---

## Kurulum Öncesi / Sonrası Gereksinimler

Kurulum sihirbazı aşağıdaki bağımlılıkları otomatik denetler ve eksik olanları bildirir:

1. **Graphify (`graphifyy`) — Zorunlu (Kod Bilgi Grafı & MCP):**
   ```bash
   pip install graphifyy
   ```
   Kurulum sırasında eksikse sihirbaz kurmayı teklif eder (veya `--install-graphify` ile otomatik kurar). Tüm hedefler için `python -u -m graphify.serve` MCP sunucusu yapılandırılır. Projede `graphify-out/graph.json` üretmek için `graphify extract . --code-only`, güncellemek için `graphify update .` kullanılır.

2. **Flutter Specialist Bağımlılıkları (Flutter/Dart projeleri için):**
   - **Antigravity:** Agent Marketplace üzerinden resmi **Flutter** eklentisini (`flutter_dart-mcp-server` ve resmi Flutter/Dart skill'leri) indirmeniz gerekir. Antigravity açılış hook'u (`detect_flutter_project.py`) `pubspec.yaml` algıladığında `roots` kaydını ve uzman delegasyonunu otomatik bildirir.
   - **Claude Code / OpenAI Codex:** Flutter SDK (3.35+ / Dart 3.9+) kurulu olmalı ve resmi Dart MCP sunucusu (`dart mcp-server`) etkinleştirilmelidir.

3. **NotebookLM Researcher (Opsiyonel):**
   `researcher` ajanını kullanmak isterseniz:
   ```bash
   pip install notebooklm-mcp-cli
   nlm login
   ```

---

## Platformlara Göre Kurulan Dosyalar

| Platform | Hedef Konum (Global) | Proje Konumu (`--scope project`) | Üretilen Yapı |
|---|---|---|---|
| **Antigravity** | `~/.gemini/config/plugins/agy-dev-team/` | `<proje>/.gemini/plugins/agy-dev-team/` | `plugin.json`, `agents/*.md`, `skills/*/SKILL.md`, `rules/`, `scripts/`, `hooks.json`, `mcp_config.json` |
| **Claude Code** | `~/.claude/` | `<proje>/.claude/` ve `CLAUDE.md` | `agents/*.md`, `skills/*/SKILL.md`, `CLAUDE.md` (işaretçili merge), `settings.json` (`mcpServers.graphify`) |
| **OpenAI Codex** | `~/.codex/` | `<proje>/.codex/`, `.agents/skills/`, `AGENTS.md` | `agents/*.toml`, `skills/*/SKILL.md`, `AGENTS.md` (işaretçili merge), `config.toml` (`[mcp_servers.graphify]`) |

Mevcut `CLAUDE.md`, `AGENTS.md`, `settings.json` ve `config.toml` dosyalarındaki kişisel kurallar ve diğer MCP sunucuları korunur.

---

## Kaldırma

```bash
# Tüm platformlardan (global) kaldır
python install.py --target all --uninstall --non-interactive

# Belirli bir platform veya proje kapsamından kaldır
python install.py --target claude --scope project --project-dir /proje/yolu --uninstall
```

---

## Diğer Dokümanlar

- Platform dosya düzeni, frontmatter/TOML dönüşüm şeması ve işaretçi kuralları: [docs/PLATFORMS.md](docs/PLATFORMS.md)
- Sürüm geçmişi: [CHANGELOG.md](CHANGELOG.md)
