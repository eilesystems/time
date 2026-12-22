"""Tell me in Teams that a note reached GitHub."""
import html
import os

from note import target
from worklog import read_day, send, today


def main():
    note = os.environ["NOTE"].replace("\r", "").strip()
    if note.lower() in ("help", "/help"):
        return  # help already sends its own reply
    day, _ = target(note, today())
    meta, tasks = read_day(day)
    result = "Saved" if os.environ.get("CHANGED") == "true" else "Nothing changed"
    status = f", {meta}" if meta else ""
    lines = [f"<b>{result}:</b> {html.escape(note)}", html.escape(f"{day:%a %m/%d}{status}")]
    lines += [f"• {html.escape(task)}" for task in tasks] or ["No tasks."]
    send("<br>".join(lines))


if __name__ == "__main__":
    main()
