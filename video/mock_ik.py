"""Video için UYDURMA verili örnek İK sayfası. Gerçek okuma kodunu bu sayfada çalıştırıp görüntü alır.
Çalıştırma (proje kökünden): python -m video.mock_ik
"""
import os
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

from timesheet import hr

ASSETS = Path(__file__).resolve().parent / "assets"
STYLE = """<meta charset="utf-8"><style>body{margin:0;font-family:sans-serif;background:#f3f4f6;color:#1f2937}
header{background:#1e3a5f;color:#fff;padding:22px 40px;font-size:28px}
.box{background:#fff;margin:30px auto;padding:30px;border-radius:14px;width:80%}
input,button{display:block;width:100%;box-sizing:border-box;font-size:26px;padding:16px;margin:16px 0}
table{width:100%;border-collapse:collapse;font-size:26px}td,th{padding:18px;border-bottom:1px solid #e5e7eb;text-align:left}
.ok{color:#15803d;font-weight:bold}pre{font-size:26px;line-height:1.8;background:#111827;color:#e5e7eb;padding:30px;border-radius:12px}</style>"""
HEAD = STYLE + "<header>Örnek İK Portalı (uydurma veri)</header>"
LOGIN = HEAD + """<form class="box" style="width:40%" onsubmit="this.style.display='none';return false">
<h2>Giriş</h2><input type="text" placeholder="Kullanıcı adı"><input type="password" placeholder="Şifre"><button>Giriş yap</button></form>"""
ROWS = [("07 Eylül 2026", "09 Eylül 2026", "2"), ("15 Eylül 2026", "15 Eylül 2026", "0,5"),
        ("21 Eylül 2026", "23 Eylül 2026", "2")]
LEAVES = HEAD + """<div class="box"><h2>İzin Geçmişim</h2><table>
<tr><th>Tür</th><th>Başlangıç</th><th>İşe dönüş</th><th>Gün</th><th>Durum</th></tr>""" + "".join(
    f"<tr><td>Yıllık İzin</td><td>{a}</td><td>{b}</td><td>{n}</td><td class='ok'>Onaylandı</td></tr>"
    for a, b, n in ROWS) + "</table></div>"


def main():
    ASSETS.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        (tmp / "login.html").write_text(LOGIN, encoding="utf-8")
        (tmp / "izin.html").write_text(LEAVES, encoding="utf-8")
        here = Path.cwd()
        os.chdir(tmp)  # okuma kodunun kaydı geçici klasöre gitsin
        try:
            text = hr.fetch_text({"PIK_URL": (tmp / "login.html").as_uri(),
                                  "PIK_LEAVE_URL": (tmp / "izin.html").as_uri(),
                                  "PIK_USER": "ornek.kullanici", "PIK_PASSWORD": "ornek-sifre"})
        finally:
            os.chdir(here)
        found = hr.month_leaves(hr.parse(text), 2026, 9, lambda year: {})
        result = HEAD.replace("Örnek İK Portalı (uydurma veri)", "Timesheet Asistanı: okunan izinler") + \
            "<div class='box'><pre>" + "\n".join(f"{day:%d.%m.%Y}   {amount:g} gün" for day, amount in sorted(found.items())) + \
            f"\n\nToplam: {sum(found.values()):g} gün (İK ile aynı)</pre></div>"
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1280, "height": 620}, device_scale_factor=2)
            for name, content in (("ik_giris", LOGIN), ("ik_liste", LEAVES), ("ik_sonuc", result)):
                page.set_content(content)
                if name == "ik_giris":
                    page.fill("input[type=text]", "ornek.kullanici")
                    page.fill("input[type=password]", "ornek-sifre")
                page.screenshot(path=ASSETS / f"{name}.png")
            browser.close()


if __name__ == "__main__":
    main()
