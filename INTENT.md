# INTENT: Timesheet Asistanı

> Durum: onaylandı (26 Aralık 2026). **(öneri)** ile işaretli maddeler asistanın önerisiydi ve bu onayla kabul edildi.

## Problem
Her ay timesheet'i Excel'e doldurup mail atmak gerekiyor. Bunu ayın 25-31'u arasında benim yerime yapan bir asistan istiyorum.

## Kimin için
Benim için: timesheet'ini Excel şablonuyla gönderen bir yazılım mühendisi.

## Ne yapmalı
- Excel şablonunu doldursun ve her ayın 25-31'u arasında mail atsın.
- Mail onayım beklenmeden otomatik gitsin, sorun varsa dursun.
- Sorun olduğunda bana nedenini bildirsin. **(öneri)**
- Aynı ay için ikinci kez mail atmasın. **(öneri)**
- İzinlerimi düz cümleyle yazabileyim ("12'sinde yarım gün izinliyim"), yapay zekâ bunu tarihe ve süreye çevirsin. Emin olamazsa mail gitmesin. **(öneri)**

- İzinlerimi İK sayfasından kendisi okusun. Yalnızca "Onaylandı" olanları alsın, hiçbir şeyi değiştirmesin. Okuyamazsa ya da gün sayısı tutmazsa mail gitmesin ve bana haber versin. İzni cümleyle ya da formdan girme seçeneği de kalsın. (eklendi: 27 Aralık 2026)

### Doldurma kuralları

| Gün | Offshore (saat) | İzin Günleri (gün) |
|---|---|---|
| İş günü | 8 | boş |
| Tam gün izin | boş | 1 |
| Yarım gün izin | 4 | 0.5 |
| Resmi tatil, tam gün | 0 | 1 |
| Resmi tatil, yarım gün | 4 | 0.5 |
| Hafta sonu **(öneri)** | boş | boş |

Onsite satırı boş kalır. **(öneri)**

## Öncelik
Control konusu derinlemesine ele alınacak.

## Kapsam dışı (öneri)
- Onsite/Offshore ayrımını gün gün belirlemek
- Birden fazla kişinin timesheet'i
- İzin talebi açmak veya İK sisteminde herhangi bir şeyi değiştirmek
- Mail gittikten sonra değişen izinler için otomatik düzeltme maili

## İşe yaradığını nasıl ölçeceğiz (öneri)
- Örnek aylarda (tam ve yarım tatil, izin, hafta sonu) doldurulan her hücre beklenen değerle aynı.
- Bilerek bozulan senaryoların hiçbirinde mail gitmiyor.
- Örnek izin cümlelerinde yanlış tarih veya süre ile gönderim sayısı sıfır.
- Her ay için 25-31 arasında tam olarak bir mail gidiyor, sorun varsa bir uyarı geliyor.

## Kısıtlar
Depo herkese açık: yalnızca örnek veri kullanılır. Mail adresleri ve şifreler yalnızca `.env` dosyasında durur.
