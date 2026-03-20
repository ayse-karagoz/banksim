# Agent Dersleri

Bu dosya geliştirme sürecinde yapılan hatalardan veya kullanıcı geri bildirimlerinden
çıkarılan dersleri barındırır. Agent her yeni göreve başlamadan önce bu dosyayı okur.

## Format

### [DERS-XXX] Kısa başlık
- **Tarih:** YYYY-MM-DD
- **Bağlam:** Hata nerede oluştu?
- **Problem:** Ne yanlış yapıldı?
- **Çözüm:** Nasıl düzeltildi?
- **Kural:** Bundan sonra ne yapılmalı?

---

### [DERS-001] Service layer ile CreateView kullanırken `self.object`
- **Tarih:** 2026-03-20
- **Bağlam:** `RegisterView` içinde kullanıcı oluşturma akışı service layer'a taşındı.
- **Problem:** `CreateView.form_valid()` benzeri davranışta `self.object` set edilmediği için `get_success_url()` çağrısı hata verdi.
- **Çözüm:** Service layer dönüşü olan `User` nesnesi `self.object` olarak set edildi.
- **Kural:** Generic edit view'larında obje create/save işlemi view dışında yapılıyorsa framework'ün beklediği state (`self.object`) korunmalı.
