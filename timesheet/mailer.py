"""Mail oluşturur, gönderir ve ayda bir kez gönderimi garanti eder."""
import json
import smtplib
from email.message import EmailMessage
from pathlib import Path


def build(sender, recipient, month_key, attachment):
    msg = EmailMessage()
    msg["From"], msg["To"] = sender, recipient
    msg["Subject"] = f"Timesheet {month_key}"
    msg.set_content(f"Merhaba,\n\n{month_key} timesheet ektedir.\n")
    msg.add_attachment(
        Path(attachment).read_bytes(), maintype="application",
        subtype="vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename=Path(attachment).name)
    return msg


def smtp_send(msg, env):
    with smtplib.SMTP_SSL(env["SMTP_HOST"], int(env.get("SMTP_PORT", "465")), timeout=30) as smtp:
        smtp.login(env["SMTP_USER"], env["SMTP_PASSWORD"])
        smtp.send_message(msg)


def send_once(ledger_path, month_key, send):
    path = Path(ledger_path)
    ledger = json.loads(path.read_text()) if path.exists() else {}
    if ledger.get(month_key) == "sent":
        return "already_sent"
    if ledger.get(month_key) == "sending":
        raise RuntimeError("Önceki gönderimin sonucu belirsiz; gönderilenler kutusunu kontrol edin")
    ledger[month_key] = "sending"
    path.write_text(json.dumps(ledger))
    send()  # hata olursa kayıt 'sending' kalır: otomatik yeniden deneme yok
    ledger[month_key] = "sent"
    path.write_text(json.dumps(ledger))
    return "sent"
