"""Ay sonu çalışması. Varsayılan demo: mail yerine outbox/ klasörüne yazar."""
import argparse
import json
import os
import subprocess
import sys
from datetime import date
from pathlib import Path

from . import calendar_engine, excel, gates, hr, mailer


def load_json(path):
    return json.loads(Path(path).read_text()) if Path(path).exists() else {}


def run(today, root=Path("."), env=os.environ, holidays=None, send=False, dry_run=False):
    if (root / "STOP").exists():
        return "stopped"
    if today.day < 25:
        return "outside_window"
    data, out = root / "data", root / "outbox"
    data.mkdir(exist_ok=True)
    out.mkdir(exist_ok=True)
    if send and load_json(data / "ledger.json").get(f"{today:%Y-%m}") == "sent":
        return "already_sent"  # İK'ya boşuna giriş yapma
    if load_json(data / "pending.json"):
        raise RuntimeError("Netleşmemiş izin kaydı var")
    if holidays is None:
        holidays = calendar_engine.turkey_holidays(today.year, load_json(data / "holiday_overrides.json"))
    leaves = {date.fromisoformat(k): v for k, v in load_json(data / "leaves.json").items()}
    if any(v not in (0.5, 1) for v in leaves.values()):
        raise RuntimeError("İzin süresi 0.5 veya 1 olmalı")
    if env.get("PIK_URL"):  # İK kaydı, aynı gün için elle girilenin yerine geçer
        records = hr.parse(hr.fetch_text(env))
        overrides = load_json(data / "holiday_overrides.json")
        found = hr.month_leaves(records, today.year, today.month,
                                lambda y: calendar_engine.turkey_holidays(y, overrides))
        leaves |= found
        print("İK'dan okunan izinler:", {str(d): v for d, v in sorted(found.items())})
    key = f"{today:%Y-%m}"
    template = Path(env.get("TEMPLATE_PATH") or root / "templates/timesheet_sample.xlsx")
    if not template.exists():
        if env.get("TEMPLATE_PATH"):  # kendi şablonu bulunamadıysa örnekle gönderme
            raise RuntimeError(f"Şablon bulunamadı: {template}")
        template.parent.mkdir(parents=True, exist_ok=True)
        excel.create_sample_template(template)
    output = out / f"timesheet-{key}.xlsx"
    excel.fill(template, output, calendar_engine.month_values(today.year, today.month, holidays, leaves))
    errors = gates.check(today.year, today.month, excel.read(output), holidays)
    if errors:
        raise RuntimeError("; ".join(errors))
    if dry_run:
        return "dry_run"
    if not send:
        msg = mailer.build("demo@example.com", "yonetici@example.com", key, output)
        (out / f"mail-{key}.eml").write_bytes(bytes(msg))
        return "demo"
    recipient = env["TIMESHEET_TO"]
    if recipient not in env.get("ALLOWED_RECIPIENTS", "").split(","):
        raise RuntimeError("Alıcı izinli listede değil")
    msg = mailer.build(env["SMTP_USER"], recipient, key, output)
    return mailer.send_once(data / "ledger.json", key, lambda: mailer.smtp_send(msg, env))


def notify(message, root=Path(".")):
    """Hatayı data/errors.log dosyasına yazar; Windows'ta ekrana pencere açar."""
    (root / "data").mkdir(exist_ok=True)
    with (root / "data/errors.log").open("a", encoding="utf-8") as log:
        log.write(f"{date.today()} {message}\n")
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.user32.MessageBoxW(None, message, "Timesheet Asistanı", 0x30 | 0x1000)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--date", type=date.fromisoformat, default=date.today())
    p.add_argument("--send", action="store_true", help="gerçek mail gönder")
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()
    if len(sys.argv) == 1:  # argümansız: web arayüzü
        ui = Path(__file__).with_name("ui.py")
        sys.exit(subprocess.call([sys.executable, "-m", "streamlit", "run", str(ui),
                                  "--server.showEmailPrompt=false",
                                  "--browser.gatherUsageStats=false"]))
    try:
        print(run(a.date, send=a.send, dry_run=a.dry_run))
    except Exception as error:
        message = f"UYARI, gönderim yapılmadı veya sonucu belirsiz: {error}"
        print(message, file=sys.stderr)
        if a.send:  # zamanlanmış çalışmada ekrana bakan yok
            notify(message)
        sys.exit(1)
