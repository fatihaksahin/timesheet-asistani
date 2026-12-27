"""Demo videosunun HyperFrames kompozisyonunu (index.html) ve müziğini üretir."""
import math
import struct
import wave
from pathlib import Path

HERE = Path(__file__).parent
# (başlık, altyazı, görsel, süre)
SCENES = [
    ("Timesheet Asistanı", "Aylık timesheet'i doldurur, denetler ve mail atar", None, 4),
    ("İK girişi", "İK sayfasına kendisi giriş yapar (örnek sayfa, uydurma veri)", "ik_giris", 4),
    ("İzin geçmişi", "Yalnızca onaylı izinleri okur, hiçbir şeyi değiştirmez", "ik_liste", 5),
    ("Gün hesabı", "Dönüş günü sayılmaz; toplam tutmazsa mail gitmez", "ik_sonuc", 5),
    ("İzin", "İzni düz cümleyle yaz: yapay zekâ tarihe ve süreye çevirir", "izin", 6),
    ("Ay önizleme", "Saatleri kurallar hesaplar, kontrol kapıları geçilmeden mail gitmez", "onizleme", 6),
    ("İzleme", "Modelin araç çağrıları ve token kullanımı kayda geçer", "izleme", 5),
    ("Ölçülen sonuç", "44 cümle: doğru 32'den 36'ya, yanlış kayıt 12'den 1'e", "degerlendirme", 6),
    ("uv run timesheet", "Tek komutla başlar", None, 4),
]
FADE = 0.7
TOTAL = sum(s[3] for s in SCENES)


def html():
    clips, tweens, start = [], [], 0
    for i, (title, caption, image, length) in enumerate(SCENES):
        shown = length + (FADE if i < len(SCENES) - 1 else 0)
        body = f'<img src="assets/{image}.png" alt="">' if image else ""
        clips.append(
            f'<div id="s{i}" class="clip {"shot" if image else "card"}" data-start="{start}" '
            f'data-duration="{shown}" data-track-index="{i}" style="z-index:{i}">'
            f'<h1>{title}</h1>{body}<p>{caption}</p></div>')
        if i:
            tweens.append(f'tl.fromTo("#s{i}", {{opacity: 0}}, {{opacity: 1, duration: {FADE}}}, {start});')
        tweens.append(f'tl.fromTo("#s{i} h1", {{y: 40, opacity: 0}}, {{y: 0, opacity: 1, duration: 0.6}}, {start + 0.3});')
        tweens.append(f'tl.fromTo("#s{i} p", {{y: 30, opacity: 0}}, {{y: 0, opacity: 1, duration: 0.6}}, {start + 0.8});')
        if image:
            tweens.append(f'tl.fromTo("#s{i} img", {{scale: 0.95}}, {{scale: 1.02, duration: {shown}, ease: "none"}}, {start});')
        start += length
    tweens.append(f'tl.to("#s{len(SCENES) - 1}", {{opacity: 0, duration: 0.8}}, {TOTAL - 0.8});')
    newline = "\n      "
    return f'''<!doctype html>
<html lang="tr">
<head>
  <meta charset="UTF-8">
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
  <style>
    body {{ margin: 0; background: #0e0d0c; }}
    #root {{ position: relative; width: 1920px; height: 1080px; overflow: hidden; background: #0e0d0c; font-family: sans-serif; color: #f4f1ea; }}
    .clip {{ position: absolute; inset: 0; background: #0e0d0c; }}
    h1 {{ position: absolute; top: 50px; left: 80px; right: 80px; margin: 0; font-size: 60px; }}
    img {{ position: absolute; top: 180px; left: 110px; width: 1700px; height: 690px; object-fit: contain; }}
    p {{ position: absolute; bottom: 60px; left: 160px; right: 160px; margin: 0; padding: 22px; text-align: center; font-size: 40px; background: #2a2724; border-radius: 16px; }}
    .card h1 {{ top: 380px; text-align: center; font-size: 110px; }}
    .card p {{ bottom: 360px; background: none; font-size: 46px; }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="demo" data-start="0" data-duration="{TOTAL}" data-width="1920" data-height="1080">
    {(newline[:5]).join(clips)}
    <audio id="muzik" src="assets/music.wav" data-start="0" data-duration="{TOTAL}" data-track-index="10" data-volume="1"></audio>
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
    const tl = gsap.timeline({{ paused: true }});
    {newline[:5].join(tweens)}
    window.__timelines["demo"] = tl;
  </script>
</body>
</html>
'''


def music(path, seconds, rate=22050):
    """Telifsiz, kodla üretilen sakin fon müziği."""
    chords = [(220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (196.0, 246.9, 293.7), (164.8, 196.0, 246.9)]
    frames = bytearray()
    for n in range(int(seconds * rate)):
        t = n / rate
        chord = chords[int(t // 4) % 4]
        swell = min(1, (t % 4) / 0.8, (4 - t % 4) / 0.8)
        pad = sum(math.sin(2 * math.pi * f * t) for f in chord) / 3 * swell
        beat = t % 0.5
        note = chord[int(t * 2) % 3] * 2
        pluck = math.sin(2 * math.pi * note * t) * math.exp(-7 * beat) * min(1, beat / 0.01)
        fade = min(1, t / 1.5, (seconds - t) / 2)
        frames += struct.pack("<h", int(32767 * 0.95 * fade * (0.6 * pad + 0.35 * pluck)))
    with wave.open(str(path), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(rate)
        out.writeframes(bytes(frames))


if __name__ == "__main__":
    (HERE / "index.html").write_text(html(), encoding="utf-8")
    music(HERE / "assets" / "music.wav", TOTAL)
