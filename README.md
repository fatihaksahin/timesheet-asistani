# Timesheet Asistanı
Aylık timesheet'i Excel şablonuna doldurur, denetler ve ayın 25'inden son gününe kadar olan pencerede mail atar. İzinler düz Türkçe cümleyle yazılır ("28 aralıkta yarım gün izinliyim") ya da isteğe bağlı olarak İK sayfasından okunur.

## Çalıştırma
Gerekenler: [uv](https://docs.astral.sh/uv/).

    uv run timesheet

Tarayıcıda arayüz açılır. Anahtar yoksa izinler formdan girilir ve gerçek mail gönderilmez.

Yapay zekâ ile: `.env.example` dosyasını `.env` olarak kopyalayın, [Gemini anahtarınızı](https://aistudio.google.com/apikey) `GEMINI_API_KEY` satırına yazın:

    uv run --env-file .env timesheet

Ücretsiz katmanda yalnızca örnek veri kullanın: içerik Google ürünlerini geliştirmek için kullanılır.

| İş | Komut |
|---|---|
| Deneme: İK'dan okur, Excel'i doldurur, mail atmaz | `uv run --env-file .env timesheet --dry-run` |
| Ay sonu çalışması (demo) | `uv run timesheet --date 2026-12-25` |
| Gerçek gönderim | `uv run --env-file .env timesheet --send` |
| Terminalden izin | `uv run --env-file .env timesheet-izin` |
| Testler | `uv run python -m unittest -v` |
| Değerlendirme | `uv run --env-file .env python -m evals.run` |

Zamanlama: `--send` komutunu Windows Görev Zamanlayıcı veya cron ile ayın 25-31'inde her gün çalıştırın. Aynı ay ikinci kez gönderilmez. Gönderim hata alırsa `data/errors.log` dosyasına yazılır, Windows'ta ayrıca uyarı penceresi açılır. Proje klasörüne `STOP` adlı dosya koymak gönderimi kapatır. Ayın 25'inden önce komutlar `outside_window` yazar; aynı ay gönderilmişse `--send` `already_sent` yazar.

### Windows Görev Zamanlayıcı
PowerShell'de, **proje klasörünün içindeyken** (her gün 10:00; kaçırılırsa bilgisayar açılınca çalışır):

```powershell
$action = New-ScheduledTaskAction -Execute (Get-Command uv).Source -Argument "run --env-file .env timesheet --send" -WorkingDirectory (Get-Location).Path
$trigger = New-ScheduledTaskTrigger -Daily -At 10:00
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName "Timesheet" -Action $action -Trigger $trigger -Settings $settings
```
Kontrol: `Get-ScheduledTask -TaskName "Timesheet"`. Kaldırma: `Unregister-ScheduledTask -TaskName "Timesheet"`.

### Gmail ile gönderim
`.env`: `SMTP_HOST=smtp.gmail.com`, `SMTP_PORT=465`, `SMTP_USER`, `SMTP_PASSWORD` ([uygulama şifresi](https://myaccount.google.com/apppasswords), boşluksuz ve tırnaksız), `TIMESHEET_TO`, `ALLOWED_RECIPIENTS`. Kendi şablonunuz için `TEMPLATE_PATH`.

## Kullanılan kurs konuları
| Alan | Konu | Nerede |
|---|---|---|
| Context | System prompt | `timesheet/agent.py`, `instruction` |
| Context | Context engineering | Aynı yerde: tarih, yaklaşan tatiller, kayıtlı izinler |
| Context | Hafıza | `timesheet/leaves.py`: `leaves.json`, `memory.json` |
| Action | Tool'lar | `timesheet/agent.py`, `tools_for` |
| Action | Skill | `skills/timesheet-kurallari/SKILL.md` |
| Action | Agent SDK (Google ADK) | `timesheet/agent.py` |
| Control | Hook'lar (ADK callback) | `before_tool`, `after_tool` |
| Control | Harness | Araç izin listesi, çağrı sınırı, `timesheet/gates.py`, gönderim defteri |
| Control | Observability | `data/trace.jsonl`, arayüzde İzleme sekmesi |
| Control | Evaluation | `evals/` |

## Araçlar ve neden seçildikleri
| Araç | Neden |
|---|---|
| Google ADK | Agent için araç, callback ve Skill desteğini birlikte veriyor. Plan Claude Agent SDK ile başladı, Gemini'ye geçilince değişti. |
| Gemini API | Ücretsiz katmanı var. Ölçümde `gemini-3.5-flash-lite` kullanıldı; günlük istek sınırı 44 cümlelik ölçüme yetiyordu. |
| ADK callback'leri (hook) | İzin verilmeyen araç çağrısını modelin sözüne bırakmadan kodda engelliyor ve her çağrıyı kaydediyor. |
| Skill | Doldurma kuralları koddan ve ana talimattan ayrı, tek dosyada duruyor. |
| Streamlit | Arayüz yalnızca Python ile yazılıyor, ayrı bir ön yüz gerekmiyor. |
| Playwright | İzin geçmişi İK'nın web sayfasında. Adımlar her seferinde aynı olduğu için yapay zekâlı tarayıcı agent'ı yerine sabit betik: tekrarlanabilir, sayfa verisi modele gitmiyor. |
| uv | Python sürümünü ve paketleri kendisi kuruyor; proje tek komutla başlıyor. |
| HyperFrames | Videoyu HTML'den üretiyor; yapay zekâ sahneleri kod olarak yazabiliyor, video yeniden üretilebiliyor. |
| Claude (geliştirme agent'ı) | Plan, kod, testler, belgeler ve video kaynağı onunla birlikte hazırlandı. |

Kullanılmayanlar: **RAG** (aranacak bir belge yığını yok) ve **MCP** (üç küçük araç için ayrı sunucu gereksizdi, doğrudan ADK fonksiyon araçları yeterli).

## Ölçülen sonuç
44 etiketli Türkçe cümle (`evals/cases.py`), model `gemini-3.5-flash-lite`, tek çalıştırma, 27 Aralık 2026.

| Sistem | Ölçülen | Doğru | Yanlış kayıt | Belirsizde soru | Hata |
|---|---|---|---|---|---|
| Önce: yalın prompt | 44/44 | 32 (%73) | 12 | 5/12 | 0 |
| Sonra: agent | 44/44 | 36 (%82) | 1 | 9/12 | 0 |

Yanlış kayıt 12'den 1'e indi. Hedef 0 idi, henüz sağlanmadı. Agent 3 belirsiz cümlede soru sormadı. Sınırlar: cümleleri projeyi geliştiren yapay zekâ yazdı, set küçük, sonuç tek modele ve tek çalıştırmaya ait.

## Demo video
[video/demo.mp4](video/demo.mp4): uygulamanın ekranlarında gezen, altyazılı, geçişli ve fon müzikli kısa demo. Sahneleri, altyazıları ve müziği yapay zekâ hazırladı, [HyperFrames](https://github.com/heygen-com/hyperframes) ile işlendi. Yeniden üretmek için (Node 22.19+ ve FFmpeg):

    cd video
    npx hyperframes render

## İK sayfasından izin okuma (isteğe bağlı)
`.env` dosyasına `PIK_URL` (giriş sayfası), `PIK_LEAVE_URL` (izin geçmişi sayfası), `PIK_USER`, `PIK_PASSWORD` yazın. Bir kez `uv run playwright install chromium` çalıştırın. Deneme (mail gitmez, ayın 25'i veya sonrası):

    uv run --env-file .env timesheet --dry-run --date 2026-12-27

Yalnızca "Onaylandı" kayıtları okunur. Okunamaz veya gün sayısı tutmazsa gönderim durur. Şifre `.env` dosyasında düz metindir. Şirketinizin otomasyona izin verdiğinden emin olun.
