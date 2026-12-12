---
description: Dart ve Flutter dosyalarında resmi dart-mcp-server araçlarını (önce roots kaydıyla), resmi Flutter/Dart skill'lerini ve çok dosyalı işlerde flutter-specialist ajanını otomatik devreye sokar.
trigger: glob
globs: "**/*.dart"
---

# Otomatik Flutter & Dart Geliştirme Kuralı

Bu projede `.dart` dosyaları üzerinde çalışırken resmi Flutter AI iş akışını uygula:

1. **`flutter_dart-mcp-server` / `dart mcp-server` Kök Kaydı (`roots` Zorunluluğu):**
   - `analyze_files`, `lsp`, `pub`, `read_package_uris` veya `rip_grep_packages` MCP araçlarını çağırmadan **önce oturumda bir kez** proje kökünü `file:///` URI biçimiyle (ters eğik çizgi `\` yerine `/`) kaydet:
     `roots(command="add", uris=["file:///path/to/project"])`
   - Çalışan bir uygulamaya bağlanırken önce `dtd` (`command: "listDtdUris"` -> `command: "connect"`), ardından `hot_reload` / `hot_restart` / `widget_inspector` / `get_runtime_errors` çağır.
   - Windows ortamında `rg` komutu yüklü olmayabilir; metin aramalarında yerleşik arama araçlarını (veya `Select-String`) kullan.
2. **Resmi Skill Rehberleri:** Katmanlı mimari (`flutter-apply-architecture-best-practices`), uyarlanabilir ekranlar (`flutter-build-responsive-layout`), layout taşmaları (`flutter-fix-layout-issues`), yönlendirme (`flutter-setup-declarative-routing`) ve widget testleri (`flutter-add-widget-test`) için kurulu resmi Flutter/Dart skill'lerini referans al.
3. **Otomatik Uzman Delegasyonu:**
   - **Kademe 1 ($\le 2$ dosya ve $\le 100$ satır):** Doğrudan düzenle, `analyze_files` ve çalışan uygulama varsa `hot_reload` uygula.
   - **Kademe 2 ($3+$ dosya veya $> 100$ satır yeni ekran/özellik/mimari):** Kodlamayı `modular-coder` yerine **`flutter-specialist`** ajanına devret.
   - **Erişilebilirlik (WCAG / a11y):** Erişilebilirlik denetimlerini (mevcutsa) resmi **`flutter_a11y_agent`** alt ajanına yönlendir.
