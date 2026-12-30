"""Persistent local notes with atomic file replacement."""
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from threading import RLock
from uuid import uuid4


class NotesStore:
    def __init__(self, path):
        self.path = Path(path)
        self.lock = RLock()

    def _read(self):
        if not self.path.exists():
            return []
        data = json.loads(self.path.read_text(encoding="utf-8"))
        if not isinstance(data, list) or not all(
            isinstance(n, dict) and all(isinstance(n.get(k), str)
                                        for k in ("id", "title", "content", "created_at"))
            for n in data
        ):
            raise ValueError("Invalid notes file.")
        return data

    def _write(self, notes):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp = self.path.with_name(self.path.name + "." + uuid4().hex + ".tmp")
        try:
            temp.write_text(json.dumps(notes, ensure_ascii=False, indent=2), encoding="utf-8")
            os.replace(temp, self.path)
        finally:
            temp.unlink(missing_ok=True)

    def manage(self, action, title="", content="", query="", note_id=""):
        try:
            with self.lock:
                notes = self._read()
                if action == "save":
                    title, content = title.strip(), content.strip()
                    if not title or not content:
                        return {"ok": False, "error": "A title and content are required to save a note."}
                    if len(title) > 200 or len(content) > 12000:
                        return {"ok": False, "error": "The title or content is too long."}
                    note = {"id": uuid4().hex[:12], "title": title,
                            "content": content,
                            "created_at": datetime.now(timezone.utc).isoformat()}
                    notes.append(note)
                    self._write(notes)
                    return {"ok": True, "message": "Note saved.", "note": note}
                if action == "list":
                    return {"ok": True, "count": len(notes), "notes": [
                        {k: n[k] for k in ("id", "title", "created_at")} for n in notes
                    ]}
                if action == "search":
                    query = query.strip().casefold()
                    if not query:
                        return {"ok": False, "error": "Enter a search term."}
                    matches = [n for n in notes if query in
                               (n["title"] + " " + n["content"] + " " + n["id"]).casefold()]
                    return {"ok": True, "count": len(matches), "notes": matches}
                if action == "delete":
                    note = next((n for n in notes if n["id"] == note_id.strip()), None)
                    if note is None:
                        return {"ok": False, "error": "No note with that exact ID. List or search notes first."}
                    self._write([n for n in notes if n["id"] != note["id"]])
                    return {"ok": True, "message": "Note deleted.", "id": note["id"], "title": note["title"]}
                return {"ok": False, "error": "Choose save, list, search or delete."}
        except (OSError, ValueError, TypeError):
            return {"ok": False, "error": "The notes file could not be accessed. Please check it and try again."}
