---
name: dependency-mapper
description: >-
  SADECE kullanıcı açıkça '/dependency-mapper' yazdığında kullanılır.
  Normal sorularda bu dosyayı OKUMAYIN; resmi Graphify kuralları zaten AGENTS.md içinde yüklüdür.
---

# Dependency Mapper (`/dependency-mapper`)

Kullanıcı `/dependency-mapper` komutunu çalıştırdığında resmi `graphify` CLI aracını kullan:
1. Graf yoksa `graphify extract . --code-only`, varsa `graphify update .` çalıştır.
2. İstenen analize göre `graphify query "<soru>"`, `graphify path "<A>" "<B>"`, `graphify explain "<sembol>"`, `graphify affected "<sembol>"` veya `graphify god-nodes` sonuçlarını özetle.
