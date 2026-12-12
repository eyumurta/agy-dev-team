🌐 **Türkçe** | [English](AGENTS.en.md)

# Ajan Rehberi (`docs/AGENTS.md`)

`agy-dev-team` paketindeki 8 ajanın rolleri, tetiklenme koşulları, yetki/araç sınırları ve örnek kullanımları.

---

## 1. `master-planner` (`/master-planner`)

- **Ne Yapar?** Ana orkestratördür. Görevleri 3 kademeli akıllı delegasyonla yönetir; büyük işlerde Graphify ile hedef dosya/sembol konumlarını çıkarır, alt ajanlara kilitli Arayüz Sözleşmesi verir, paralel çalışmada aynı dosyayı iki ajana atamaz ve açık daemon süreçlerini iş bitiminde kapatır.
- **Ne Zaman Devreye Girer?** Varsayılan ana ajan olarak oturum başında veya `/master-planner` ile.
  - *Kademe 1 ($\le 2$ dosya ve $\le 100$ satır):* İşi alt ajan çağırmadan kendisi çözer.
  - *Kademe 2 ($3+$ dosya veya $> 100$ satır):* `flutter-specialist` veya `modular-coder` ajanına devreder.
  - *Kademe 3 (API sözleşmesi, kritik iş mantığı, $4+$ dosya veya test/inceleme talebi):* `.cache/last_review.diff` üretip `qa-tester` ve `code-reviewer` ajanlarını paralel başlatır.
- **Yetki & Araç Sınırları:** Tam okuma, yazma, düzenleme, komut çalıştırma (`auto`), alt ajan yönetimi (`invoke_subagent`, `swarm`), web arama ve Graphify MCP/CLI erişimine sahiptir.
- **Örnek Kullanım:** `/master-planner "Yeni kullanıcı profili API'sini ve arayüzünü planla, kodla ve doğrula"`

---

## 2. `modular-coder` (`/modular-coder`)

- **Ne Yapar?** Kendisine verilen hedef dosya, satır aralığı ve Arayüz Sözleşmesine (endpoint, JSON anahtarları, parametre şeması) sadık kalarak modüler ve atomik kod yazar.
- **Ne Zaman Devreye Girer?** Flutter dışı projelerde Kademe 2 ($3+$ dosya veya $> 100$ satır) geliştirme/refactor işlerinde veya `/modular-coder` komutuyla.
- **Yetki & Araç Sınırları:** Kod okuma/yazma/düzenleme ve komut çalıştırma (`auto`) yetkisine sahiptir. Bağlam için `graphify query` / `explain` / `affected` kullanır; değişen dosyalarda hızlı statik analiz çalıştırır, `graphify update .` ile grafı günceller ve `.git` varsa **yerel commit** atar (`push` yapmaz).
- **Örnek Kullanım:** `/modular-coder "Verilen JSON sözleşmesine göre auth servisini güncelle"`

---

## 3. `flutter-specialist` (`/flutter-specialist`)

- **Ne Yapar?** Flutter ve Dart projelerinde katmanlı mimari (`UI` / `Logic` / `Data`), resmi Flutter/Dart skill'leri, statik analiz (`dart analyze` / `analyze_files`) ve çalışan uygulamada hot-reload akışıyla geliştirme yapar.
- **Ne Zaman Devreye Girer?** `pubspec.yaml` içinde `flutter:` bulunan projelerde Kademe 2 işlerinde, `**/*.dart` kuralı veya `SessionStart` hook'u ile otomatik yönlendirmede ya da `/flutter-specialist` ile (erişilebilirlik denetimlerinde varsa `flutter_a11y_agent` ile birlikte).
- **Yetki & Araç Sınırları:** Kod yazma/düzenleme, komut çalıştırma (`auto`), **Flutter/Dart MCP** (`roots`, `analyze_files`, `lsp`, `pub`, `dtd` -> `hot_reload` / `widget_inspector`) ve Graphify CLI kullanır. Kod değişikliği yaptıysa `dart analyze` + `graphify update .` sonrası **yerel commit** atar; salt okunur inceleme görevlerinde dosya değiştirmez ve commit atmaz.
- **Örnek Kullanım:** `/flutter-specialist "Ayarlar ekranındaki layout taşmasını gider ve responsive yapıya geçir"`

---

## 4. `dependency-mapper` (`/dependency-mapper`)

- **Ne Yapar?** Sıfır LLM tokeniyle yerel Tree-sitter kod bilgi grafı (`graphify-out/graph.json`) oluşturur, günceller ve mimari/etki sorguları (`query`, `path`, `explain`, `affected`, `god-nodes`) çalıştırıp kısa özet döner.
- **Ne Zaman Devreye Girer?** Projede `graphify-out/` grafı henüz yoksa, büyük mimari/etki analizi gerektiğinde veya `/dependency-mapper` komutuyla.
- **Yetki & Araç Sınırları:** Dosya okuma/arama ve `graphify` CLI çalıştırma (`auto`) yetkisine sahiptir. Uygulama kodu yazmaz (`write_file`/`edit_file` yoktur) ve Git commit atmaz; `graph.json` içeriğini ham olarak dökmez.
- **Örnek Kullanım:** `/dependency-mapper "Projenin bilgi grafını çıkar ve en bağımlı modülleri listele"`

---

## 5. `qa-tester`

- **Ne Yapar?** Son değişen modüller için izole ortamda hedef odaklı testler çalıştırır, çıktıyı `.cache/qa_test.log` dosyasına yazar ve sonucu kısa özet kartıyla raporlar.
- **Ne Zaman Devreye Girer?** Kademe 3 doğrulama aşamasında (`code-reviewer` ile paralel) veya açıkça test koşumu istendiğinde.
- **Yetki & Araç Sınırları:** Komut çalıştırma (`auto`) ve dosya yazma yetkisi vardır; ancak **üretim kodunu asla değiştirmez** (yazma yetkisini yalnızca `tests/` veya `.cache/` altında kullanır). Canlı testlerde izole port açar, iş bitiminde süreçleri kapatır ve Git commit atmaz.
- **Örnek Kullanım:** `Değişen ödeme modülünün testlerini izole ortamda koş ve .cache/qa_test.log özetini dön`

---

## 6. `code-reviewer`

- **Ne Yapar?** `.cache/last_review.diff` ve diff satırlarının dar çevresini ($\le 90$ satır) inceleyerek API sözleşmesi uyumu, Windows `encoding='utf-8'` eksikleri, kaynak/süreç sızıntıları, güvenlik açıkları ve mantık hatalarını denetler.
- **Ne Zaman Devreye Girer?** Kademe 3 doğrulama aşamasında (`qa-tester` ile paralel) veya salt okunur kod incelemesi istendiğinde.
- **Yetki & Araç Sınırları:** Tam **salt okunur** ajandır (`commandExecutionPolicy: "off"`). Yalnızca `read_file` ve `send_message` araçlarına sahiptir; komut çalıştıramaz, dosya yazamaz/düzenleyemez ve commit atamaz.
- **Örnek Kullanım:** `Son diff'i API sözleşmesi, encoding ve güvenlik açıkları açısından denetle`

---

## 7. `doc-writer`

- **Ne Yapar?** `graphify-out/graph.json` veya ilgili kaynak dosyaları referans alarak kısa, pratik `README`, API referansı ve `CHANGELOG` dokümanları hazırlar; yalnızca değişen bölümleri günceller.
- **Ne Zaman Devreye Girer?** **Yalnızca kullanıcı açıkça dokümantasyon onayladığında** veya istediğinde. Onay belirsizse dosya yazmadan durumu raporlar.
- **Yetki & Araç Sınırları:** Yalnızca dokümantasyon dosyalarını görüntüleme, yazma ve düzenleme (`view_file`, `write_file`, `edit_file`) yetkisine sahiptir. Komut çalıştırma kapalıdır (`commandExecutionPolicy: "off"`), kod dosyalarına dokunmaz ve Git commit atmaz.
- **Örnek Kullanım:** `README.md ve CHANGELOG.md dosyalarını yeni sürüm değişiklikleriyle güncelle`

---

## 8. `researcher` (`/researcher`)

- **Ne Yapar?** Google NotebookLM'e bağlı RAG araştırmacısıdır. Büyük PDF ve kılavuzları bağlama yüklemeden `notebooklm-mcp-cli` üzerinden defterleri sorgular ve kaynaklı, kısa bulgular getirir.
- **Ne Zaman Devreye Girer?** Opsiyonel `notebooklm-mcp-cli` kuruluysa, NotebookLM defterlerinin sorgulanması istendiğinde veya `/researcher` komutuyla.
- **Yetki & Araç Sınırları:** `python -m notebooklm_tools.cli.main` komutlarını (`auto`) çalıştırır. Uygulama kodu yazmaz ve Git commit atmaz; oturum geçersizse kimlik bilgilerini aşmaya çalışmaz, kullanıcıdan `login` çalıştırmasını ister.
- **Örnek Kullanım:** `/researcher "NotebookLM'deki mimari kılavuzdan kimlik doğrulama akışını özetle"`
