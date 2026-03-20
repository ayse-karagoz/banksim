# Agent Workflows

## Genel Çalışma Akışı

Her göreve başlamadan önce agent şu adımları izler:

1. **Bağlam Kontrolü** — `_agent/` altındaki tüm dosyaları oku (rules, lessons, history, todo).
2. **Todo Güncelleme** — Mevcut görevi `todo.md` dosyasına ekle veya güncelle.
3. **Kural Uyumu** — `rules.md` dosyasında uygulanabilir kural var mı kontrol et.
4. **Ders Kontrolü** — `lessons.md` dosyasını oku; geçmişte benzer hata yapılmış mı bak.
5. **Geliştirme** — Görevi gerçekleştir.
6. **Test** — Değişikliklerin testlerini yaz ve çalıştır.
7. **History Güncelleme** — Tamamlanan işi `history.md` dosyasına yaz.
8. **Todo Güncelleme** — Tamamlanan maddeyi işaretle ya da kaldır.

## Özellik Geliştirme Workflow'u

[Prompt Al] → [_agent/ dosyalarını oku] → [Todo'ya ekle]
→ [Model → Migration → View → Form → Template → URL → Test]
→ [Smoke test] → [History'ye yaz] → [Todo'yu güncelle]

## Bug Fix Workflow'u

1. Hatayı `todo.md` dosyasına `[BUG]` etiketi ile ekle.
2. `lessons.md` dosyasında benzer derse bak.
3. Root cause analizi yap, fix uygula, test yaz.
4. Dersi `lessons.md` dosyasına ekle.
5. `history.md` dosyasına yaz.

## Migration Workflow'u

1. Model değişikliğini uygula.
2. `makemigrations` çalıştır, migration dosyasını gözden geçir.
3. `migrate` çalıştır.
4. Varsa fixture'ları güncelle.

## Code Review Kontrolleri

- `transaction.atomic()` finansal işlemlerde kullanılmış mı?
- `select_for_update()` transfer servisinde var mı?
- Tüm POST formlarında `{% csrf_token %}` var mı?
- `Decimal` kullanılıyor, `float` yok mu?
- Gizli değerler `.env` dosyasında mı?
- Her view'da `@login_required` veya `LoginRequiredMixin` var mı?
