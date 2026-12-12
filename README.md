🌐 **Türkçe** | [English](README.en.md)

<div align="center">

# Antigravity Dev Team (`agy-dev-team`)

**Minimum token odaklı, Graphify (Tree-sitter AST/MCP) destekli çoklu-ajan yazılım geliştirme paketi.**

![Sürüm](https://img.shields.io/badge/version-2.0.0-blue?style=flat-square)
![Platformlar](https://img.shields.io/badge/platforms-Antigravity%20%C2%B7%20Claude%20Code%20%C2%B7%20Codex-6e5494?style=flat-square)
![Python](https://img.shields.io/badge/python-3.9%2B-3776ab?style=flat-square)
![Sıfır Bağımlılık](https://img.shields.io/badge/installer-zero%20dependencies-2ea44f?style=flat-square)

**Yazar:** Muhammed Selim Erkühük · [Ajan Rehberi](docs/AGENTS.md) · [Platform Referansı](docs/PLATFORMS.md) · [Sürüm Notları](CHANGELOG.md)

</div>

---

## Hızlı Kurulum

```bash
git clone <repo-url>
cd Agent
```

**İnteraktif sihirbazı başlatın:**

```powershell
# Windows (PowerShell)
.\install.ps1
```

```bash
# macOS / Linux
chmod +x install.sh && ./install.sh
```

```bash
# Doğrudan Python ile (tüm platformlar)
python install.py
```

**Tekil platform veya tüm platformlara doğrudan kurulum:**

```bash
# Antigravity
python install.py --target antigravity --non-interactive

# Claude Code
python install.py --target claude --non-interactive

# OpenAI Codex CLI
python install.py --target codex --non-interactive

# Hepsi (Graphify dahil)
python install.py --target all --non-interactive --install-graphify
```

---

## Nasıl Kullanılır?

Kurulumdan sonra Antigravity, Claude Code veya Codex oturumunuzu açıp doğrudan doğal dille görev vermeniz yeterlidir:

1. **Otomatik Kullanım (Önerilen):** Özel bir komut yazmadan isteğinizi söyleyin; sistem işin boyutuna göre doğrudan çözer veya ilgili uzman ajanı (`modular-coder`, `flutter-specialist`, `qa-tester`, `code-reviewer`) kendisi devreye alır.
   ```text
   Bu projenin mimarisini Graphify ile çıkar ve kritik modülleri özetle
   Login servisi için yeni bir endpoint ekle, test et ve incele
   Bu Flutter ekranındaki layout taşmasını düzelt
   ```
2. **Doğrudan Slash Komutları (İsteğe Bağlı):** Belirli bir ajanı doğrudan çağırmak isterseniz:
   ```text
   /dependency-mapper   # Graphify bilgi grafını oluştur / güncelle / etki analizi yap
   /master-planner      # Büyük görevi 3 kademeli delegasyonla planla
   /modular-coder       # Hedef modülü kodla ve yerel commit al
   /flutter-specialist  # Flutter/Dart mimari ve analiz akışını uygula
   /researcher          # NotebookLM defterlerinden kaynaklı yanıt getir
   ```
3. **Dokümantasyon:** `doc-writer` yalnızca siz açıkça *"dokümantasyon oluştur"* dediğinizde çalışır.

---

## Gereksinimler

> [!IMPORTANT]
> **Graphify (`graphifyy[mcp]`) — Zorunlu:** Kod bilgi grafı ve MCP sunucusu (`graphify.serve`) için gereklidir:
> ```bash
> pip install "graphifyy[mcp]"
> ```
> Kurulum sihirbazı eksikse tek onayla kurar veya `--install-graphify` bayrağıyla otomatik yükler.

> [!NOTE]
> **Flutter Specialist (Flutter/Dart projeleri için):**
> - **Antigravity:** Agent Marketplace üzerinden resmi **Flutter** eklentisini (`flutter_dart-mcp-server` ve resmi Flutter/Dart skill'leri) kurun.
> - **Claude Code / OpenAI Codex:** **Flutter SDK (3.35+ / Dart 3.9+)** kurulu olmalı ve resmi **`dart mcp-server`** etkinleştirilmelidir.

- **NotebookLM Researcher (Opsiyonel):** `researcher` ajanını kullanmak için `pip install notebooklm-mcp-cli && nlm login`.

---

## 8 Uzman Ajan

| Ajan | Görevi | Yetki | Skill |
|---|---|---|---|
| `master-planner` | 3 kademeli delegasyon uygulayan ana orkestratör | `auto` | `/master-planner` |
| `modular-coder` | Hedef modül ve arayüz sözleşmesine sadık geliştirici | `auto` | `/modular-coder` |
| `flutter-specialist` | Flutter/Dart katmanlı mimari, analiz ve hot-reload uzmanı | `auto` | `/flutter-specialist` |
| `dependency-mapper` | Graphify ile bilgi grafı oluşturma ve etki analizi | `auto` | `/dependency-mapper` |
| `qa-tester` | Üretim koduna dokunmadan izole test koşucusu | `auto` | — |
| `code-reviewer` | Salt okunur diff, API sözleşmesi ve güvenlik denetçisi | `off` | — |
| `doc-writer` | Yalnızca açık onayla README/API/CHANGELOG yazarı | `off` | — |
| `researcher` | Opsiyonel Google NotebookLM RAG araştırmacısı | `auto` | `/researcher` |

> Her ajanın rolü, tetiklenme eşiği ve araç sınırları için: [docs/AGENTS.md](docs/AGENTS.md)

## 3 Kademeli Akıllı Delegasyon

| Kademe | Eşik | Davranış |
|---|---|---|
| **1 — Doğrudan Çözüm** | $\le 2$ dosya **ve** $\le 100$ satır değişiklik, soru-cevap | Alt ajan çağrılmaz; ana ajan doğrudan düzenler ve hızlı statik analiz çalıştırır. |
| **2 — Modüler Kodlama** | $3+$ dosya **veya** $> 100$ satır yeni özellik / refactor | Flutter/Dart projelerinde `flutter-specialist`, diğer dillerde `modular-coder` çalışır. |
| **3 — Bağımsız Doğrulama** | API sözleşmesi, kritik iş/veri mantığı, $4+$ dosya veya test/inceleme talebi | `qa-tester` ve `code-reviewer` paralel çalıştırılır. |

---

<details>
<summary>Gelişmiş CLI Seçenekleri ve Kaldırma</summary>

### `install.py` Parametreleri

| Parametre | Varsayılan | Açıklama |
|---|---|---|
| `--target {antigravity,claude,codex,all}` | İnteraktif / `all` | Kurulum veya kaldırma yapılacak hedef platform(lar). |
| `--scope {global,project}` | `global` | Ev dizinine (`global`) veya proje içine (`project`) kurulum. |
| `--project-dir <yol>` | Geçerli dizin | `--scope project` kullanıldığında hedef proje kökü. |
| `--python <yol>` | Aktif Python | MCP ve hook komutlarına yazılacak Python yürütücüsü. |
| `--install-graphify` | Kapalı | `graphifyy[mcp]` eksikse sormadan kurar. |
| `--skip-deps-check` | Kapalı | Bağımlılık denetimini ve bildirimleri atlar. |
| `--non-interactive` | Kapalı | Kullanıcı girdisi beklemeden varsayılanlarla çalışır. |
| `--uninstall` | Kapalı | Seçilen platform(lar)dan `agy-dev-team` bileşenlerini kaldırır. |

### Proje Bazlı Kurulum ve Kaldırma

```bash
# Proje dizinine kurulum (.gemini / .claude / .codex)
python install.py --target all --scope project --project-dir /proje/yolu --non-interactive

# Tüm platformlardan (global) temiz kaldırma
python install.py --target all --uninstall --non-interactive

# Tek platformdan proje kapsamlı kaldırma
python install.py --target claude --scope project --project-dir /proje/yolu --uninstall
```

Ayrıntılı ajan rehberi için [docs/AGENTS.md](docs/AGENTS.md), platformlara göre üretilen dosya yolları, frontmatter/TOML/JSON dönüşüm şeması ve idempotent merge işaretçileri için [docs/PLATFORMS.md](docs/PLATFORMS.md), sürüm geçmişi için [CHANGELOG.md](CHANGELOG.md) dosyasına bakın.

</details>
