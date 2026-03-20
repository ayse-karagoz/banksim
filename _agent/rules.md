# Proje Kuralları

## Genel Yazılım Geliştirme Kuralları

- Her fonksiyon tek bir iş yapmalı (Single Responsibility).
- Magic number kullanma; sabitler için `constants.py` oluştur.
- Tüm public metodlara docstring yaz.
- Değişken isimleri anlamlı ve İngilizce olmalı.

## Django Kuralları

- `settings.py` dosyasını ortamlara böl (base/dev/prod); tek dosya kullanma.
- Tüm gizli değerleri `.env` dosyasında tut; `python-decouple` kullan.
- View içinde iş mantığı yazma; business logic `services.py` dosyasına taşı.
- N+1 sorgu problemine dikkat et; `select_related` ve `prefetch_related` kullan.
- URL'leri `name` parametresiyle isimlendir; template'de `{% url %}` kullan.
- `DEBUG=True` ile production'a çıkma.

## Finansal İşlem Kuralları

- Para transferi işlemleri her zaman `transaction.atomic()` ile sarılmalı.
- Transfer öncesi `select_for_update()` ile hesapları kilitle.
- Bakiye güncelleme: önce sender'dan düş, sonra receiver'a ekle; ikisi aynı transaction içinde.
- Negatif bakiye kontrolü işlem öncesinde yapılmalı.
- Her transfer sonrası `Transaction` kaydı oluşturulmalı.
- Para birimi olarak `Decimal` kullan; `float` kesinlikle yasak.
- Tutar alanları: `DecimalField(max_digits=12, decimal_places=2)`.
- Cross-currency transferde uygulanan kur `Transaction.applied_rate` alanına snapshot olarak yazılmalı.

## Döviz Kuru Kuralları

- Aktif kur `ExchangeRate` modelinden alınır; kod içinde sabit kur tanımlama.
- Kur yalnızca admin panelinden güncellenir.
- Kurlar `Decimal` olarak saklanır.
- Kur bulunamazsa transfer iptal edilir, kullanıcıya hata gösterilir.
- Sadece görüntüleme için yapılan kur dönüşümleri veritabanına yazılmaz.

## Güvenlik Kuralları

- Her view'da `@login_required` veya `LoginRequiredMixin` kullan.
- Başka kullanıcının hesabına erişimi ownership check ile engelle.
- CSRF token tüm POST formlarında bulunmalı; HTMX için header'da ilet.
- User input'u her zaman form validasyonundan geçir; ham `request.POST` kullanma.
- Hata mesajları iç detay sızdırmamalı.

## UI Kuralları

- Tailwind CDN kullan.
- HTMX ile partial update yap; full page reload'dan kaçın.
- Tüm form submit'leri için Django messages ile başarı/hata mesajı göster.
- Mobile-first responsive tasarım.

## Test Kuralları

- Her yeni model için en az 1 unit test.
- Para transferi için happy path + edge case testleri yaz.
- Atomik işlemler için `TransactionTestCase` kullan.
- Test verisi için fixture veya `factory_boy` kullan; gerçek veri kullanma.

## Proje Kararları

- Kullanıcı başına 1 banka hesabı (v1).
- Hesap bir `base_currency` seçer (TRY veya USD); bakiye o birimde saklanır.
- Dashboard'da ikinci para birimi mock kurla hesaplanıp gösterilir; veritabanına yazılmaz.
- Minimum transfer tutarı: 1 (seçilen para birimi).
- Başlangıç bakiyesi: 10.000 (base_currency cinsinden).
- Market ürünleri admin paneli üzerinden yönetilir.
- İşlem geçmişi salt okunurdur; silme ve düzenleme yoktur.
