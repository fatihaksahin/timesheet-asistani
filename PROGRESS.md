# PROGRESS: Timesheet Asistanı

> Durum: uygulama, ölçüm ve video tamam. Aşağıdaki plan son hâle göre güncellendi; değişikliklerin nedeni Günlük bölümünde.

## Temel ilke
Yapay zekâ yalnızca izin cümlesini anlar. Saatleri kurallar hesaplar, göndermeye kod karar verir. Modelin mail gönderme aracı yoktur.

## Mimari

```mermaid
flowchart LR
  U[Web arayüzü] --> A[İzin agent'ı - Google ADK]
  K[Skill: doldurma kuralları] --> A
  A <--> T[Araçlar]
  T <--> L[(Hafıza: izinler ve tercihler)]
  S[Zamanlayıcı 25-31] --> O[Headless çalışma]
  O --> C[Takvim motoru]
  L --> C
  H[Resmi tatiller] --> C
  IK[İK sayfası - Playwright, salt okunur] --> C
  C --> X[Excel yazıcı]
  X --> V{Kontrol kapıları}
  V -- geçti --> M[Mail gönderici]
  V -- kaldı --> N[Uyarı, gönderim yok]
  M --> D[(Gönderim defteri)]
  A -. callback kayıtları .-> R[(Trace)]
  R --> U
```

| Bileşen | Görevi |
|---|---|
| Web arayüzü | İzin sohbeti, ay önizlemesi, kapı sonuçları, trace ve eval ekranı |
| İzin agent'ı | Türkçe cümleyi araçlarla izin kaydına çevirir, belirsizse soru sorar |
| Hafıza | İzinler, tercihler ve geçmiş düzeltmeler |
| Takvim motoru ve Excel yazıcı | Hücreleri kurallarla hesaplayıp şablonu doldurur |
| Kontrol kapıları ve mail | Dosyayı bağımsız denetler, geçerse gönderir |
| Değerlendirme ve trace | Agent'ın nasıl çalıştığını ölçer ve gösterir |

## Kütüphaneler
| Amaç | Seçim |
|---|---|
| Paket ve ortam | uv, Python 3.11+ |
| Agent | `google-adk` (araçlar, callback, skill), Gemini |
| Arayüz | Streamlit |
| İK okuma | Playwright |
| Excel | openpyxl |
| Tatiller | `holidays` (Türkiye, PUBLIC ve HALF_DAY) |
| Mail | standart `smtplib` |
| Test | standart `unittest` |

## Veri
- `templates/timesheet_sample.xlsx`: ekran görüntüsüne göre hazırlanan örnek şablon
- `data/leaves.json`: izinler (gerçek dosya commit edilmez)
- `data/holiday_overrides.json`: tatil düzeltmeleri, ek idari izinler
- `data/ledger.json`: hangi ay ne zaman gönderildi (commit edilmez)
- `evals/`: örnek aylar ve etiketli izin cümleleri
- `.env`: API anahtarı, SMTP bilgileri, alıcı, ad soyad

## Çalışma ve yayın
Tek komut: `uv run timesheet`. Varsayılan demo modunda örnek veriyle açılır ve mail göndermek yerine `outbox/` klasörüne yazar. Yapay zekâ kısmı için kişinin kendi API anahtarı gerekir; anahtar yoksa izinler formdan girilir. Gerçek gönderim `.env` ile açılır. Zamanlanmış çalışma Windows Görev Zamanlayıcı veya cron ile yapılır.

## Control (derinlemesine)
1. **Hook'lar (ADK callback):** `before_tool_callback` izin verilmeyen araçları ve geçersiz çağrıları engeller; `after_tool_callback` her çağrıyı kaydeder; araç kullanmadan biten tur bir kez yeniden denenir.
2. **Harness:** agent yalnızca izin ekleme, silme ve listeleme araçlarını görür. Mail gönderme aracı yoktur. Tur sayısı sınırlıdır.
3. **Kontrol kapıları:** hücreler geri okunur; Offshore 0, 4, 8 veya boş, izin 0.5, 1 veya boş olabilir. Tatil verisi eksikse, izin belirsizse veya alıcı listede değilse gönderim durur.
4. **Gönderim güvenliği:** 25-31 penceresi, ayda bir kez, `--dry-run`, kapatma anahtarı. Sonuç belirsizse yeniden deneme yok, uyarı var.
5. **Observability:** agent'ın araç çağrıları ve token kullanımı `data/trace.jsonl` dosyasında.
6. **Evaluation:** aşağıdaki ölçümler.

## Kurs konuları
| Alan | Konu | Nerede |
|---|---|---|
| Context | System prompt | İzin agent'ının talimatı |
| Context | Context engineering | Modele yalnızca bugünün tarihi, o ayın tatilleri ve izinleri verilir |
| Context | Hafıza | Oturumlar arası izin, tercih ve düzeltme kayıtları |
| Action | Tool'lar | ADK fonksiyon araçları |
| Action | Skill | Doldurma kurallarını anlatan `SKILL.md` |
| Action | Agent SDK (ADK) | Arayüz ve terminaldeki izin agent'ı |
| Control (derin) | Hook'lar, harness, observability, evaluation | Yukarıdaki bölüm |

RAG kullanılmıyor: aranacak bir belge yığını yok, eklemek yapay olurdu.

## Değerlendirme (ölçülmüş sonuç)
- **Önce ve sonra:** aynı en az 40 etiketli Türkçe izin cümlesi, önce yalın prompt ile, sonra hafıza, araç ve hook'larla çalıştırılır. Ölçülenler: tarih ve süre doğruluğu, belirsizlerde soru sorma oranı, yanlış kayıt sayısı (hedef 0).
- **Örnek aylar:** her hücre beklenen değerle karşılaştırılır.
- **Bozma testleri:** eksik tatil verisi, bozuk şablon, SMTP hatası, çift çalıştırma, enjeksiyon cümlesi. Hiçbirinde yanlış mail gitmemeli.
- Sonuç tablosu ve örnek trace'ler README'ye konur.

## Plan
1. İskelet: AGENTS.md, README taslağı, .gitignore, .env.example
2. Takvim motoru, örnek şablon, Excel yazıcı ve testleri
3. Kontrol kapıları, mail, gönderim defteri, bozma testleri
4. İzin agent'ı: araçlar, skill, hafıza, hook'lar, trace
5. Önce ve sonra değerlendirmesi
6. Web arayüzü ve tek komutla başlatma; temiz kurulumda deneme
7. README, herkese açık GitHub deposu (göndermeyi siz yaparsınız)
8. HyperFrames veya brag ile video: ekranlarda gezinen, arka plan müziği, altyazı ve geçişli

## Kabul kriterleri
| Kriter | Karşılığı |
|---|---|
| 1. Gerçek ihtiyaç | Aylık timesheet |
| 2. En az üç bileşen | Arayüz, agent, hafıza, araçlar, mail, trace ve eval |
| 3. Kurs konuları | Kurs konuları tablosu |
| 4. Başkası için de çalışır, video | `uv run timesheet`, plan 6 ve 8 |
| 5. Ölçülmüş sonuç | Değerlendirme bölümü |
| 6. Dört belge, herkese açık depo | INTENT, README, PROGRESS, AGENTS; plan 7 |

## Onaylanan ek kurallar
| Durum | Offshore | İzin |
|---|---|---|
| Tam gün resmi tatilde izin | 0 | 1 (bir kez) |
| Yarım gün tatil ve kalan yarıda izin | boş | 1 |
| Hafta sonuna denk gelen tatil veya izin | boş | boş |

## Kararlar
- Kabul kriterleri geldikten sonra: arayüz eklendi, doğrudan API yerine Agent SDK seçildi (skill, hook ve headless için).
- İzinleri model yorumlar, saatleri kod hesaplar: sonuç tekrarlanabilir ve test edilebilir olsun.
- Gönderim onaysız: isteğiniz. Bu yüzden güvence kontrol kapılarında.

## İşe yaramayanlar
- Kurs sayfası (ai-bazaar.lokum.dev) açılamadı. Konu listesi artık kabul kriterlerinden alınıyor.

## Günlük
### 26 Aralık 2026
- Plan onaylandı. Eklendi: proje iskeleti, takvim motoru, Excel yazıcı, kontrol kapıları, mail ve defter, testler.
- İzinler YAML yerine `leaves.json`: ek kütüphane gerekmiyor.
- Gönderim penceresi şubatta ayın son gününde biter.
- Denenemeyenler: geliştirme ortamında ağ yok; `holidays` kurulamadı (testler elle verilen tatillerle çalışıyor), `uv run` ve gerçek SMTP denenmedi.
- Kurulum hatası: `holidays` 0.111 Python 3.11+ istiyor, proje 3.10 da kabul ediyordu. Alt sınır 3.11 yapıldı.
- İstek: çalışma aralığı ayın 25'inden son gününe (30'lu aylarda 30, şubatta 28/29, diğerlerinde 31). Ayın tüm günleri doldurulur.
- İzin agent'ı eklendi: MCP araçları, skill, hafıza, PreToolUse/PostToolUse/Stop hook'ları, trace.
- Netleşmeyen cümle `pending.json` yazar ve gönderimi durdurur (varsayılan kapalı).
- Agent gerçek SDK ve modelle denenmedi; özellikle skill seçenekleri doğrulanmalı.
- Karar (kullanıcı isteği): Claude yerine Gemini, Claude Agent SDK yerine Google ADK. Yukarıdaki plandaki hook'lar ADK callback'leridir (`before_tool_callback`, `after_tool_callback`); Stop hook yerine araçsız biten turda tek tekrar.
- MCP çıkarıldı: araçlar ADK fonksiyon araçları oldu. Kurs konularındaki "Tool'lar ve MCP" satırı artık yalnızca tool'lardır.
- Skill `skills/` klasörüne taşındı. ADK sürümü gerçek modelle henüz denenmedi.
- Hata: ADK `opentelemetry.util.genai` modülünü bulamadı (ModuleNotFoundError). `opentelemetry-util-genai` bağımlılıklara eklendi; kullanıcıda henüz doğrulanmadı.
### 27 Aralık 2026
- Gemini agent'ı kullanıcıda çalıştı; yoğun modelde 503 alındı, lite modele geçildi, yavaş bulundu.
- Eklendi: Streamlit arayüzü, 44 etiketli cümle, önce/sonra değerlendirmesi, bozma testleri, README.
- Modele yaklaşan resmi tatiller de veriliyor.
- Ay sonu çalışması yapay zekâ kullanmadığı için "headless agent" iddiası kaldırıldı.
- Arayüz ve değerlendirme henüz gerçek kütüphane ve modelle çalıştırılmadı.
- Hata: `templates/` klasörü yokken örnek şablon yazılamıyordu (test klasörü kendisi açtığı için yakalamadı). Klasör artık oluşturuluyor; `TEMPLATE_PATH` yanlışsa örnek şablon kullanılmıyor, gönderim duruyor.
- 503 yoğunluk hataları için model çağrılarına 5 denemeli, artan beklemeli yeniden deneme eklendi (gerçek modelle doğrulanmadı).
- Arayüz kullanıcıda çalıştı (izin kaydı ve ay önizlemesi doğru). Başarılı kayıttan sonra eski uyarı ekranda kalıyordu; sayfa yeniden çiziliyor. Boş hücreler artık "None" görünmüyor.
- Değerlendirme hatası: yalın prompt tarafında geçici istemci nesnesi istek bitmeden kapanıyordu ("client has been closed"). İstemci değişkende tutuluyor.
- Değerlendirme hatası: google-genai 3.0 varsayılan API sürümünü v1 yaptı ve `gemini-flash-latest` orada bulunamadı (404). Yalın prompt istemcisi `v1beta` kullanıyor.
- Ücretsiz katmanda günlük istek kotası 20 çıktı; 44 cümlelik ölçüm sığmıyor. Kategorilere yayılmış alt küme için `--sample N` eklendi.
- Ölçüm (gemini-3.5-flash-lite, 44 cümle): yalın prompt 32 doğru, 12 yanlış kayıt, belirsizde 5/12 soru; agent 36 doğru, 1 yanlış kayıt, 9/12 soru. "Yanlış kayıt 0" hedefi henüz sağlanmadı.
- Demo videosu için HyperFrames kompozisyonu eklendi (`video/`): 4 uygulama ekranı, altyazı, geçiş, kodla üretilen müzik. Henüz işlenmedi.
- İlk işlenen videoda ses duyulmadı. Müzik yükseltildi, audio satırına track index eklendi; sonuç henüz doğrulanmadı.
- Demo videosu HyperFrames ile işlendi, ses doğrulandı (kullanıcı).
- Zamanlanmış gönderim hatası için log ve Windows uyarı penceresi eklendi; pencere Windows'ta henüz denenmedi.
- Kullanıcı isteği ve onayı: onaylı izinler İK sayfasından Playwright ile okunuyor (yapay zekâ kullanılmıyor, sayfa verisi modele gitmiyor). Şifre kullanıcı kararıyla `.env` dosyasında. Ayrıştırma uydurma veriyle test edildi; gerçek sayfada henüz denenmedi.
- 27 Aralık: İK okuma kullanıcının bilgisayarında gerçek sayfada denendi (görünür tarayıcı, dry-run). Onaylı izinler, yarım günlü bir durum dahil, doğru okundu. Büyük harfli başlıkta i/ı farkı sorun çıkarmıştı, düzeltildi.
- Videoya İK okuma sahneleri eklendi. Görüntüler gerçek okuma kodunun uydurma verili örnek sayfada çalıştırılmasıyla üretildi (video/mock_ik.py).
- README'ye deneme komutu, Görev Zamanlayıcı ve Gmail kurulumu eklendi. Uçtan uca gerçek gönderim (Gmail) kullanıcının bilgisayarında denendi, mail ulaştı.
- Teslim öncesi kontrol: belgelerden ve testlerden gerçek izin tarihleri çıkarıldı; PROGRESS plan bölümü son hâle göre güncellendi.
- 28 Aralık: README'ye araçların seçilme gerekçeleri eklendi (teslim koşulu).
