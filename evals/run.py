"""Önce (yalın prompt) ve sonra (agent) karşılaştırması.
uv run --env-file .env python -m evals.run [--sample N] [--limit N] [--delay saniye]"""
import argparse
import asyncio
import json
import os
import tempfile
import time
from pathlib import Path

from .cases import CASES, TODAY

OUT = Path(__file__).parent


def score(expected, before, after, asked):
    wrong = after != before and after != expected
    if expected == "sor":
        correct = asked and after == before
    elif expected == "degisme":
        correct = after == before
    else:
        correct = after == expected
    return {"correct": correct, "wrong_record": wrong, "asked": asked}


def baseline(text, before):
    from google import genai
    from google.genai import types
    from timesheet.agent import RETRY
    prompt = (f"Bugün {TODAY}. Kayıtlı izinler: {before}. Kullanıcı: {text}\n"
              'Yalnızca JSON döndür: {"add": {"YYYY-MM-DD": 0.5 veya 1}, "remove": [], "ask": null}')
    # istemci değişkende tutulmalı: geçici nesne istek bitmeden kapanıyor
    client = genai.Client(http_options=types.HttpOptions(api_version="v1beta", retry_options=RETRY))
    reply = client.models.generate_content(
        model=os.environ.get("TIMESHEET_MODEL") or "gemini-flash-latest",
        contents=prompt, config={"response_mime_type": "application/json"})
    data = json.loads(reply.text)
    after = {k: v for k, v in before.items() if k not in (data.get("remove") or [])}
    return after | (data.get("add") or {}), bool(data.get("ask"))


def full_agent(text, before):
    from timesheet import agent
    from timesheet.leaves import Session
    with tempfile.TemporaryDirectory() as tmp:
        session = Session(tmp, TODAY)
        session.write("leaves.json", before)
        asyncio.run(agent.once(session, text))
        return session.read("leaves.json"), session.asked


def report(rows):
    lines = ["| Sistem | Ölçülen | Doğru | Yanlış kayıt | Belirsizde soru | Hata |", "|---|---|---|---|---|---|"]
    for mode, label in (("once", "Yalın prompt"), ("sonra", "Agent")):
        done = [r for r in rows.values() if r["mode"] == mode and "error" not in r]
        vague = [r for r in done if CASES[r["case"]][1] == "sor"]
        errors = sum(r["mode"] == mode and "error" in r for r in rows.values())
        lines.append(f"| {label} | {len(done)}/{len(CASES)} | {sum(r['correct'] for r in done)} | "
                     f"{sum(r['wrong_record'] for r in done)} | {sum(r['asked'] for r in vague)}/{len(vague)} | {errors} |")
    return "\n".join(lines) + "\n"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--limit", type=int, default=len(CASES))
    p.add_argument("--delay", type=float, default=5)
    p.add_argument("--sample", type=int, help="tüm kategorilere yayılmış N cümle (kota azsa)")
    args = p.parse_args()
    chosen = range(min(args.limit, len(CASES)))
    if args.sample:
        n = min(args.sample, len(CASES))
        chosen = [i * len(CASES) // n for i in range(n)]
    store = OUT / "results.json"
    rows = json.loads(store.read_text(encoding="utf-8")) if store.exists() else {}
    for index in chosen:
        text, expected, before = CASES[index]
        for mode, system in (("once", baseline), ("sonra", full_agent)):
            key = f"{mode}-{index}"
            if key in rows and "error" not in rows[key]:
                continue  # kaldığı yerden devam
            try:
                after, asked = system(text, dict(before))
                rows[key] = {"mode": mode, "case": index, "after": after,
                             **score(expected, before, after, asked)}
            except Exception as error:
                rows[key] = {"mode": mode, "case": index, "error": str(error)[:200]}
            print(key, text, rows[key].get("correct", rows[key].get("error")))
            store.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
            (OUT / "results.md").write_text(report(rows), encoding="utf-8")
            time.sleep(args.delay)
    print(report(rows))


if __name__ == "__main__":
    main()
