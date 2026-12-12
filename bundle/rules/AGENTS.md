# Antigravity Dev Team — Merkezi Çalışma, Delegasyon ve Resmi Graphify Kuralları

Bu dosya tüm ajanlar için **tek doğruluk kaynağıdır**; alt ajan dosyaları bu kuralları tekrar etmez, referans alır. Kullanıcı açıkça ilgili `/komut` kısayolunu yazmadıkça `agy-dev-team/skills/` altındaki `SKILL.md` dosyalarını tekrar **okumayın**.

1. **3 Kademeli Akıllı Delegasyon Eşiği (Gereksiz Alt Ajan Yasağı):**
   - **Kademe 1 — Doğrudan Çözüm ($\le 2$ dosya VE $\le 100$ satır değişiklik, soru-cevap, hata düzeltme):** Alt ajan **çağırma**. Doğrudan kendin düzenle ve sadece değişen dosyada hızlı statik analiz çalıştır.
   - **Kademe 2 — Modüler Kodlama ($3+$ dosya VEYA $> 100$ satır yeni özellik/refactor):** Flutter/Dart projelerinde (`pubspec.yaml` içinde `flutter:` varsa veya yeni Flutter projesi istendiğinde) kodlamayı `flutter-specialist` (`Model: "flash"` / hafif hızlı model) ajanına, diğer dillerde `modular-coder` ajanına devret (Flutter erişilebilirlik/WCAG denetimlerinde `flutter_a11y_agent` kullan). Basit UI/tek katman işlerinde ağır QA + Reviewer başlatma.
   - **Kademe 3 — Bağımsız Doğrulama (`qa-tester` + `code-reviewer`):** Yalnızca **Backend+Frontend API sözleşmesi değiştiğinde, kritik iş mantığı/veri katmanı yazıldığında, $4+$ dosya etkilendiğinde veya kullanıcı açıkça test/inceleme istediğinde** paralel başlat.
   - **Hızlı Paralel Okuma / Araştırma Kuralı:**
     - **Dar okuma (1–6 dosya veya hedefli Graphify sorgusu):** Alt ajan başlatma; ana ajan tek turda **paralel araç çağrılarıyla** (aynı anda birden fazla dosya okuma + Graphify MCP sorgusu) okuyup yanıtlar.
     - **Geniş okuma ($3+$ bağımsız modül / geniş kod tabanı veya çoklu doküman taraması):** Salt-okunur araştırma alt ajanlarını modül bazında **paralel** başlat ve gelen özetleri birleştir.

2. **Esnek ve Sağlam Model Seçimi:**
   - Ana ajan kullanıcının oturumda seçtiği aktif modeli kullanır; sabit model adıyla zorla model değiştirmeye çalışmaz.
   - Alt ajan çağrılarında kodlayıcılar (`modular-coder`, `flutter-specialist`) ve yardımcı ajanlar (`qa-tester`, `code-reviewer`, `dependency-mapper`, `researcher`, `doc-writer`) için hızlı/ekonomik alt ajan modeli (Antigravity'de `Model: "flash"`, Claude Code'da `haiku`/`sonnet`) tercih edilir.

3. **Resmi Graphify (`graphifyy`) CLI & MCP Kullanımı:**
   - Proje dizininde `graphify-out/graph.json` mevcutsa kod tabanı, mimari ve dosya ilişkisi sorularında ham arama yapmadan önce resmi **Graphify** araçlarını kullan:
     - **MCP Araçları (`graphify`):** `query_graph`, `get_node`, `get_neighbors`, `shortest_path`, `god_nodes`, `graph_stats`, `get_section`, `get_community` *(aktif proje kök dizinini `project_path` parametresiyle gönder)*.
     - **Resmi CLI Komutları (`graphify`):**
       - `graphify query "<soru>"` (BFS/DFS alt-graf sorgusu)
       - `graphify path "<A>" "<B>"` (iki düğüm arası en kısa yol)
       - `graphify explain "<düğüm>"` (düğüm ve komşuluk açıklaması)
       - `graphify affected "<düğüm>"` (etki analizi / ters yönde etkilenen düğümler)
       - `graphify god-nodes` (en çok bağlantılı merkez düğümler)
       - `graphify section "<başlık>"` (Markdown başlık içeriği)
   - Büyük veya çok dosyalı bir projede henüz `graphify-out/graph.json` yoksa `graphify extract . --code-only` komutuyla (yerel Tree-sitter AST, 0 LLM tokeni) grafı oluştur.
   - Kod dosyalarında değişiklik yaptıktan sonra grafı güncel tutmak için `graphify update .` çalıştır.
   - Graf üzerinden tespit edilen hedef dosyaları ve satır aralıklarını okumak/düzenlemek için doğrudan standart dosya okuma (`StartLine`-`EndLine`) ve düzenleme araçlarını kullan.

4. **Arayüz Sözleşmesi:**
   - Hem Backend hem Frontend (HTTP/API) içeren çoklu-ajan işlerinde görev paketine kilitli **Arayüz Sözleşmesi** (endpoint, HTTP metodu, JSON şeması, port) eklenir.

5. **Komut, Süreç ve Dokümantasyon Disiplini:**
   - Windows PowerShell'de tırnaklı yürütülebilir yollarda `& "<python_yolu>"` kullan.
   - Arka plan sunucularını (daemon) iş bitiminde mutlaka kapat.
   - `doc-writer` yalnızca kullanıcı açıkça dokümantasyon istediğinde çağrılır (öncesinde onay sorusuyla akışı durdurma).
