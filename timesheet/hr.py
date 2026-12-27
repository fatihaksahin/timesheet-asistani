"""İK sayfasındaki onaylı izinleri okur (yalnızca okuma)."""
import re
from datetime import date, timedelta
from pathlib import Path

MONTHS = ("ocak şubat mart nisan mayis haziran temmuz ağustos eylül ekim kasim aralik").split()
DATE = r"(\d{1,2})\s+([^\W\d_]+)\s+(\d{4})"
# başlangıç, işe dönüş, gün sayısı, durum art arda gelir
RECORD = re.compile(DATE + r"\s+" + DATE + r"\s+(\d+(?:[.,]\d+)?)\s+[•●]?\s*(onaylandi)")


def fold(text):
    """Büyük/küçük harf ve i/ı farkını yok sayar (CSS büyük harfe çevirince İ yerine I gelebiliyor)."""
    return text.replace("İ", "i").lower().replace("ı", "i").replace("\u0307", "")


def parse(text):
    """Sayfa metninden [(başlangıç, dönüş, gün)] çıkarır."""
    text = fold(text)
    if "izin geçmişim" not in " ".join(text.split()):
        raise RuntimeError("İK sayfasında 'İzin Geçmişim' bölümü bulunamadı")

    def to_date(day, month, year):
        return date(int(year), MONTHS.index(month) + 1, int(day))

    records = [(to_date(*m.group(1, 2, 3)), to_date(*m.group(4, 5, 6)), float(m.group(7).replace(",", ".")))
               for m in RECORD.finditer(text)]
    if len(records) != text.count("onaylandi"):
        raise RuntimeError("Onaylı izinlerin tamamı okunamadı")
    return records


def month_leaves(records, year, month, holidays_for):
    """{tarih: 0.5 veya 1}. holidays_for(yıl) -> {tarih: 'full' | 'half' | 'work'}."""
    first = date(year, month, 1)
    after = date(year + (month == 12), month % 12 + 1, 1)
    result = {}
    for start, back, count in records:
        end = max(back, start + timedelta(days=1))  # dönüş günü izne dahil değil
        if start >= after or end <= first:
            continue
        holidays, capacity = {}, {}
        for year_ in {start.year, end.year}:
            holidays |= holidays_for(year_)
        for n in range((end - start).days):
            day = start + timedelta(days=n)
            kind = holidays.get(day)
            size = 0 if day.weekday() >= 5 or kind == "full" else 0.5 if kind == "half" else 1
            if size:
                capacity[day] = size
        if count == sum(capacity.values()):
            taken = capacity
        elif count == 0.5 and list(capacity.values()) == [1]:
            taken = {day: 0.5 for day in capacity}
        else:
            raise RuntimeError(f"{start} izni: İK {count:g} gün diyor, takvimle dağıtılamıyor")
        for day, amount in taken.items():
            if first <= day < after:
                # yarım tatilde izin, takvim motorunda 0.5 kaydıyla işlenir
                result[day] = min(1, result.get(day, 0) + amount)
    return result


def fetch_text(env):
    """Giriş yapar ve izin sayfasının metnini döndürür. Tek giriş denemesi yapar."""
    from playwright.sync_api import sync_playwright

    missing = [k for k in ("PIK_URL", "PIK_LEAVE_URL", "PIK_USER", "PIK_PASSWORD") if not env.get(k)]
    if missing:
        raise RuntimeError(f".env eksik: {', '.join(missing)}")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=env.get("PIK_SHOW") != "1")
        try:
            page = browser.new_page()
            page.goto(env["PIK_URL"])
            password = page.locator("input[type=password]:visible").first
            password.wait_for()
            page.locator("input:visible:not([type=password]):not([type=checkbox])").first.fill(env["PIK_USER"])
            password.fill(env["PIK_PASSWORD"])
            password.press("Enter")
            try:
                password.wait_for(state="hidden")
            except Exception:
                raise RuntimeError("İK girişi başarısız (şifre, doğrulama veya sayfa değişikliği)") from None
            page.goto(env["PIK_LEAVE_URL"])
            page.get_by_text("Onaylandı").first.wait_for()
            text = page.locator("body").inner_text()
            Path("data").mkdir(exist_ok=True)  # sorun ayıklamak için; *.log depoya girmez
            Path("data/hr_page.log").write_text(text, encoding="utf-8")
            return text
        finally:
            browser.close()
