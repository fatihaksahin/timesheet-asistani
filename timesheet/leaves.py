"""İzin kayıtları, hafıza ve agent'ın callback'leri. SDK olmadan test edilebilir."""
import json
from datetime import date, datetime, timedelta
from pathlib import Path

SKILL_TOOLS = ("list_skills", "load_skill")
TOOLS = ("add_leave", "remove_leave", "list_leaves", "ask_clarification", "remember")


class Session:
    def __init__(self, data, today):
        self.data, self.today = Path(data), today
        self.data.mkdir(exist_ok=True)
        self.start_turn("")

    def read(self, name):
        path = self.data / name
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}

    def write(self, name, value):
        (self.data / name).write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")

    def start_turn(self, text):
        self.resolved = self.asked = False
        if text:  # çözülene kadar gönderim kapalı
            self.write("pending.json", {"text": text})

    def end_turn(self):
        ok = self.resolved and not self.asked
        if ok:
            self.write("pending.json", {})
        return ok

    def check(self, name, args):
        """Hata metni döndürür; sorun yoksa None."""
        if name in ("add_leave", "remove_leave"):
            try:
                day = date.fromisoformat(args["date"])
            except (KeyError, ValueError):
                return "Tarih YYYY-MM-DD olmalı"
            first = self.today.replace(day=1)
            if not first <= day <= first + timedelta(days=92):
                return "Tarih bu ay ile sonraki iki-üç ay arasında olmalı"
            if name == "add_leave" and args.get("amount") not in (0.5, 1):
                return "Süre 0.5 veya 1 olmalı"
        if name == "remember" and not 0 < len(args.get("note", "")) <= 200:
            return "Not 1-200 karakter olmalı"
        return None

    def call(self, name, args):
        if error := self.check(name, args):
            raise ValueError(error)
        leaves = self.read("leaves.json")
        if name == "ask_clarification":
            self.asked = True
            return args["question"]
        if name == "remember":
            notes = self.read("memory.json").get("notes", [])
            self.write("memory.json", {"notes": [*notes, args["note"]][-10:]})
            return "Not edildi"
        if name == "add_leave":
            leaves[args["date"]] = args["amount"]
        elif name == "remove_leave" and leaves.pop(args["date"], None) is None:
            raise ValueError("Bu tarihte izin yok")
        if name != "list_leaves":
            self.write("leaves.json", leaves)
        self.resolved = True
        return json.dumps(leaves)

    def trace(self, event, **detail):
        row = {"time": datetime.now().isoformat(timespec="seconds"), "event": event, **detail}
        with (self.data / "trace.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    def before_tool(self, tool, args, tool_context):
        """None: araç çalışır. Sözlük: araç çalışmaz, model bu hatayı görür."""
        name = tool.name
        if name in SKILL_TOOLS:
            reason = None
        elif name in TOOLS:
            reason = self.check(name, args)
        else:
            reason = "Bu araca izin yok"
        self.trace("tool_request", tool=name, input=args, denied=reason)
        return {"error": reason} if reason else None

    def after_tool(self, tool, args, tool_context, tool_response):
        self.trace("tool_done", tool=tool.name)
        return None
