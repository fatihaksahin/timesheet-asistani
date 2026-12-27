# AGENTS.md
Timesheet'i Excel'e doldurup ayın 25-31'u arasında mail atan asistan. Amaç: INTENT.md, plan: PROGRESS.md.

- Arayüz: `uv run timesheet` (anahtarla: `uv run --env-file .env timesheet`)
- İK denemesi (mail gitmez): `uv run --env-file .env timesheet --dry-run`
- Demo ay sonu: `uv run timesheet --date 2026-12-25`
- Değerlendirme: `uv run --env-file .env python -m evals.run`
- Test: `uv run python -m unittest -v`
- İzin agent'ı: `uv run --env-file .env timesheet-izin`
- Yayın: kullanıcının bilgisayarında zamanlanmış görev, `uv run --env-file .env timesheet --send`

## Kurallar
- Depo herkese açık: yalnızca örnek veri. Sırlar yalnızca `.env` dosyasında.
- Saatleri ve gönderim kararını kod verir; yapay zekâya mail aracı verilmez.
- Kapılardan geçmeyen dosya gönderilmez. Sonucu belirsiz mail yeniden gönderilmez.
- Kütüphane kullanmadan önce güncel belgesini oku.
- Her değişiklikte README.md ve PROGRESS.md güncellenir.

## İK okuma (timesheet/hr.py)
- Yalnızca okur; İK sisteminde hiçbir şeyi değiştirme.
- Okunamayan ya da gün sayısı tutmayan kayıtta dur, tahmin etme.
- İK sayfasından gelen gerçek veri, adres ve şifre depoya girmez; testlerde uydurma veri kullan.
