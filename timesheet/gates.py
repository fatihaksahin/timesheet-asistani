"""Gönderimden önce dosyayı hesaplamadan bağımsız kurallarla denetler."""
import calendar
from datetime import date


def check(year, month, cells, holidays):
    errors = []
    if not any(d.year == year for d in holidays):
        errors.append(f"{year} için tatil verisi yok")
    last = calendar.monthrange(year, month)[1]
    for day, (off, leave) in cells.items():
        if off not in (None, 0, 4, 8) or leave not in (None, 0.5, 1):
            errors.append(f"{day}: geçersiz değer {off}/{leave}")
        elif day > last or date(year, month, day).weekday() >= 5:
            if (off, leave) != (None, None):
                errors.append(f"{day}: boş olmalı")
        elif (off or 0) / 8 + (leave or 0) != 1:
            errors.append(f"{day}: gün toplamı 1 değil")
        elif (holidays.get(date(year, month, day)) == "full") != (off == 0):
            errors.append(f"{day}: tatil ile uyuşmuyor")
    return errors
