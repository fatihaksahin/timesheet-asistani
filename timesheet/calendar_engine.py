"""Her günün Offshore ve izin değerini kurallarla hesaplar."""
import calendar
from datetime import date


def turkey_holidays(year, overrides=None):
    """{tarih: 'full' | 'half' | 'work'} döndürür."""
    import holidays
    from holidays.constants import HALF_DAY, PUBLIC

    full = holidays.country_holidays("TR", years=year, categories=(PUBLIC,))
    half = holidays.country_holidays("TR", years=year, categories=(HALF_DAY,))
    result = {d: "half" for d in half} | {d: "full" for d in full}
    for text, kind in (overrides or {}).items():
        result[date.fromisoformat(text)] = kind
    return result


def day_values(day, holiday, leave):
    """(offshore, izin). leave: None, 0.5 veya 1."""
    if day.weekday() >= 5:
        return None, None
    if holiday == "full":
        return 0, 1
    if holiday == "half":
        return (None, 1) if leave else (4, 0.5)
    if leave == 1:
        return None, 1
    if leave == 0.5:
        return 4, 0.5
    return 8, None


def month_values(year, month, holidays, leaves):
    days = range(1, calendar.monthrange(year, month)[1] + 1)
    return {n: day_values(d := date(year, month, n), holidays.get(d), leaves.get(d)) for n in days}
