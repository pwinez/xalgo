# X-Algo Pro: Kapsamlı Sistem ve Mimari Analiz Raporu

## 1. Uygulamanın Amacı ve Genel Yetenekleri (Ne Yapar?)
X-Algo Pro, X (Twitter) platformu üzerinde tamamen otonom bir şekilde organik büyüme ve etkileşim sağlamak amacıyla tasarlanmış gelişmiş bir masaüstü (PyQt6) yazılımıdır. Geleneksel "bot" yazılımlarının aksine, insan davranışlarını birebir simüle ederek (stealth browser, dwell time, klavye hız simülasyonu) platformun anti-bot (ban) mekanizmalarını atlatır ve X'in "Prediction Score" algoritmasını manipüle edip etkileşim puanını (ROI) maksimize eder.

**Temel Yetenekleri:**
- **Otonom Etkileşim:** Belirlenen kotalar dahilinde X üzerinde gezinir, hedef tweetleri bulur; beğenir, RT yapar ve yapay zeka ile hedefe/tweet'e özel, bağlamı koparmayan mantıklı yanıtlar (reply) atar.
- **Yapay Zeka (Google Gemini) Entegrasyonu:** Standart ve kopyala-yapıştır bot yanıtları yerine, seçilen "Persona"nın (karakterin) tonuna ve kelime dağarcığına uygun, özgün kısa yanıtlar üretir. Ayrıca görsel içerikleri analiz edip post hazırlayabilir.
- **Stealth Tarayıcı Otomasyonu:** Playwright kullanılarak oluşturulmuş altyapı ile headless tarayıcıyı tespit edilemez hale getirir. Botların çerezleri (cookie) ile şifresiz giriş yapar.
- **Görev ve Kuyruk Yönetimi:** Celery ve Redis altyapısını kullanarak arka planda asenkron olarak sayısız hesap için eşzamanlı işlem kuyrukları oluşturur ve arayüzü dondurmaz.

---

## 2. Mimari Yapı ve Klasör Analizi
Proje, `src/` dizini altında MVC'ye benzer şekilde profesyonel olarak katmanlara ayrılmıştır:

- **`src/ui/` (Kullanıcı Arayüzü):** PyQt6 tabanlı, modern ve karanlık temalı masaüstü arayüzü. 
  - `main_window.py`: Ana navigasyon ve QStackedWidget yapısı.
  - `modules/`: Dashboard, Hesap Yönetimi, AI Planlayıcı, Otonom Etkileşim ve Persona Kurgulama sekmelerini içerir.
  
- **`src/core/` (Çekirdek İş Motoru ve Algoritma):**
  - `celery_app.py` & `task_routines.py`: Otonom etkileşim işlemlerini yürüten ve arka planda çalışan Celery worker'ları.
  - `x_algorithm.py`: X'in sızdırılmış kaynak kodlarındaki "Prediction Score" (Reply: 27x, Repost: 20x, Like: 0.5x vb.) ağırlıklarını simüle eder. Karar motoru bu puanlamaya göre öncelik belirler.
  
- **`src/browser/` (Tarayıcı ve Anti-Ban Katmanı):**
  - `browser_manager.py`: Playwright Chromium tarayıcısını "stealth" modda (navigator.webdriver vb. gizleyerek) başlatır. Proxy ve Cookie yönetimi buradadır.
  - `x_navigator.py`: Ekrandaki içeriklerle insan gibi etkileşime girer. Fare hareketleri, rastgele kaydırma (scroll), ekranda bekleme (dwell time) ve klavye klonlama yeteneklerini barındırır.
  
- **`src/ai/` (Yapay Zeka Katmanı):**
  - `gemini_client.py`: Google Gemini 2.5 Flash entegrasyonu barındırır. Hedef tweeti okuyup, ayarlanan "Persona" kurallarına göre reply (yanıt) üretir veya Persona profili çıkarır.
  - `persona.py`: Bot karakter yapılarının temel sınıfı.
  
- **`src/db/` (Veritabanı Katmanı):**
  - `models.py`: SQLAlchemy ORM yapısı. `BotAccount`, `PersonaProfile`, `ScheduledPost`, `ActionLog` tabloları bulunur. Sqlite/PostgreSQL ile çalışacak şekilde tasarlanmıştır.

---

## 3. Özelliklerin Detayları
- **Dwell Time (Ekranda Kalma) Simülasyonu:** Algoritmanın bir içeriğin okunduğunu varsaydığı süre (15-45 sn) uygulamada rastgele fare hareketleriyle (mikro hareketler) simüle edilir.
- **Humanized Scroll (İnsani Kaydırma):** Hızlı kaydırma (Fast Scroll) cezasından kaçınmak için değişken px aşımları ve bekleme süreleriyle aşağı kaydırma yapılır.
- **Dinamik Klavye Vuruşları (WPM):** Yapay zekanın ürettiği metin direkt kopyala-yapıştır yapılmaz; Playwright'ın `keyboard.type` metodu kullanılarak insanın yazma hızına (WPM) eşdeğer gecikmelerle tuşlanır.
- **Persona Kurgulama:** Kullanıcıların analiz edilmek istenen tweetleri AI'a verilerek, tamamen o kişinin dil biligisi, argosu ve yapısına uygun JSON formatında "Persona" kuralları oluşturulur.
- **Güvenli Etkileşim:** Yapılan hareketlerin veritabanına loglanması suretiyle sistem hedeflenen kota sınırlarında (örn. x kadar beğeni veya yorum hedefi varsa o kotada durarak) çalışmasını sağlar.

---

## 4. Eksik Yönler ve Potansiyel Hatalar (Code Smells & Shortcomings)

Yapılan derin statik kod analizi sonucunda aşağıdaki teknik eksiklikler ve potansiyel hatalar tespit edilmiştir:

1. **Performans Düşüklüğü Yaratan İçe Aktarmalar (Inline Imports):**
   - `task_routines.py` içerisinde `_async_custom_engagement` döngüsü içinde `import random`, `import tempfile`, `from sqlalchemy import select` gibi kütüphaneler fonksiyon içinde (ve döngü içinde) defalarca çağırılmaktadır. Bu durum Python memory optimizasyonuna aykırıdır; bu aktarımlar dosyanın en üstüne alınmalıdır.

2. **Kırılgan DOM Seçicileri (Brittle Selectors):**
   - `x_navigator.py` içerisinde `data-testid='tweet'`, `div[data-testid='tweetTextarea_0']` ve benzeri CSS/XPath seçiciler sabit (hardcoded) kullanılmıştır. Twitter (X) arayüz kodlarını çok sık günceller. Bu seçiciler değiştiğinde otomasyon tamamen çökecektir. Daha esnek bulma mantıkları veya fallback arayışları geliştirilmelidir.

3. **Göz Ardı Edilen Bağımlılık Hataları (Silent Imports):**
   - `gemini_client.py` dosyasındaki görsel analizi fonksiyonunda `import PIL.Image` çağrısı try/except bloğu içinde yapılmaktadır ancak `Pillow` kütüphanesi ortamda yüklü değilse işlem hata fırlatacak ve o thread duracaktır.

4. **Yapay Zeka API Limit Yönetimi (Rate Limit Handling) Eksikliği:**
   - Gemini API için yazılan `generate_smart_reply` fonksiyonunda sadece 2 kere deneme (retry) döngüsü vardır. Ancak "429 Too Many Requests" (Rate Limit) veya servis bazlı donmalar için spesifik bir backoff (üstel bekleme süresi) ayarlaması yoktur. Limit aşıldığında uygulama direkt çökebilir.
   
5. **Hardcoded Tür ve Fallback Mantığı:**
   - `task_routines.py` dosyanızda persona bulunamaması durumunda `persona_config = get_persona("tech")` sabit olarak kullanılmıştır. Eğer kodlanan "tech" adlı persona verilerde yüklü değilse `NoneType` hatası alınacaktır.
   
6. **Bekleme Sürelerinde Aşırı Rastgelelik (Oversleep):**
   - `x_navigator.py` içindeki `dwell_on_tweet` fonksiyonunda rastgele sleep (uyku) kullanımları otomasyonun bir adımının beklenenden çok daha uzun (dakikalarca bekleme) sürmesine neden olabilir. Minimum ile maksimum değerler daraltılmazsa sistem gereksiz yavaşlayacaktır.

7. **Arayüz (UI) Hataları İçin Global Try/Except:**
   - `main_window.py` içerisinde `sys.excepthook` ile hatalar yakalanmaktadır, ancak bu hatalar sadece terminal logger ile basılmakta kullanıcıya (Toast message, Message Dialog vb.) yansıtılmamaktadır. Kullanıcı botun hata alıp durduğunu terminali açmadan anlayamaz.

---
**Sonuç:** Sistem mimarisi (Playwright + Celery + Gemini) organik büyüme simülasyonu için teknik açıdan son derece vizyoner inşa edilmiştir. Ancak geliştirme pratiklerindeki inline import'lardan kurtulunmalı, özellikle "Twitter güncellemelerine karşı" DOM seçicilerinde dinamik arama mantıklarına geçilmeli ve hata yönetimlerinin kullanıcıya doğru bildirilmesi sağlanmalıdır.
