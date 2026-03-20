# Yapılacaklar Listesi

## Faz 1 — Temel Kurulum

- [x] Django projesi oluştur (`banksim`)
- [x] 4 app oluştur: `core`, `accounts`, `transactions`, `market`
- [x] Settings'i ortamlara böl (base/dev/prod)
- [x] `.env.example` oluştur
- [x] Tailwind CDN ve HTMX local dosyasını ekle
- [x] Base template oluştur
- [x] Django admin özelleştir
- [x] Git init + `.gitignore`

## Faz 2 — Accounts App

- [x] `UserProfile` modeli + migration
- [x] `BankAccount` modeli (base_currency alanı dahil) + migration
- [x] Kayıt formu (base_currency seçimi dahil)
- [x] Giriş / çıkış view'ları
- [x] Signal: User oluşturulduğunda `UserProfile` + `BankAccount` otomatik aç
- [x] Profil görüntüleme ve düzenleme
- [x] Admin: Kullanıcı listesi, düzenleme, silme
- [x] Unit testler

## Faz 3 — Transactions App

- [x] `ExchangeRate` modeli + migration
- [x] `Transaction` modeli (applied_rate alanı dahil) + migration
- [x] `TransactionService.transfer()` (atomik, cross-currency destekli)
- [x] `TransactionService.get_active_rate()` ve `convert_amount()`
- [x] Transfer formu + validasyon
- [x] HTMX ile onay ekranı (cross-currency'de kur bilgisi gösterir)
- [x] İşlem geçmişi (filtrelenebilir)
- [x] HTMX anlık bakiye widget'ı (çift para birimi gösterimi)
- [x] Admin'den ExchangeRate yönetimi
- [x] Unit testler (happy path + edge cases + atomicity)

## Faz 4 — Market App

- [x] `Product`, `Order`, `OrderItem` modelleri + migrations
- [x] Admin'den ürün ekleme
- [x] Ürün listeleme (grid)
- [x] Session tabanlı sepet
- [x] HTMX sepete ekle/çıkar
- [x] Checkout: bakiye kontrolü + kur dönüşümü + atomik ödeme
- [x] Sipariş onayı ve geçmişi
- [x] Unit testler

## Faz 5 — Polish ve GitHub

- [x] Demo fixture verisi (`demo_data.json`)
- [x] 404 / 500 hata sayfaları
- [x] Responsive kontrol
- [x] Tüm testler yeşil
- [x] README: kurulum, özellikler, mimari
- [ ] GitHub push
