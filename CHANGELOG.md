# Sürüm Notları (`CHANGELOG.md`)

## [2.0.0]

`agy-dev-team` paketinin ilk halka açık çoklu-platform sürümü.

### Eklenenler
- **Çoklu Platform Kurulum Sihirbazı (`install.py`, `install.ps1`, `install.sh`):** Antigravity, Claude Code ve OpenAI Codex CLI hedefleri için `global` ve `project` kapsamlı kurulum ile temiz kaldırma (`--uninstall`) desteği.
- **Format Dönüştürücü ve Idempotent Merge:** Ajan frontmatter tanımlarını Claude Code Markdown + `settings.json` ve OpenAI Codex `.toml` + `config.toml` biçimlerine dönüştürme; `<!-- AGY-DEV-TEAM:START/END -->` ve `# AGY-DEV-TEAM:MCP:START/END` işaretçileriyle mevcut kullanıcı ayarlarını koruma.
- **8 Uzman Ajan ve 5 Skill:** `master-planner`, `modular-coder`, `flutter-specialist`, `dependency-mapper`, `qa-tester`, `code-reviewer`, `doc-writer` ve `researcher` tanımları ile `/master-planner`, `/modular-coder`, `/flutter-specialist`, `/dependency-mapper`, `/researcher` skill'leri.
- **3 Kademeli Akıllı Delegasyon (`bundle/rules/AGENTS.md`):** Küçük görevlerde doğrudan çözüm, $3+$ dosya veya $> 100$ satır işlerde uzman kodlayıcı delegasyonu, kritik değişikliklerde paralel QA + Code Reviewer doğrulaması.
- **Resmi Graphify (`graphifyy`) Entegrasyonu:** Tree-sitter AST bilgi grafı (`graphify extract . --code-only`) ve `graphify.serve` MCP sunucusu otomatik yapılandırması.
- **Otomatik Flutter/Dart Algılama (`detect_flutter_project.py`, `flutter-auto-routing.md`):** `SessionStart` hook'u ile `pubspec.yaml` algılama, `roots` URI yönlendirmesi ve `flutter-specialist` delegasyonu.
- **Doğrulama Test Paketi (`tests/test_installer.py`):** Çoklu platform idempotent kurulum/kaldırma ve repo içi kişisel veri/kalıntı tarama testleri.
