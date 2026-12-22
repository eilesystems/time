"""Apply one Teams message to today's entry in YYYY/YYYY-MM.md."""
import datetime
import os
import pathlib
import re

STATUSES = ("wfh", "onsite", "off")
HEADING = re.compile(
    r"^(?P<head>##\s+\*{0,2}(?P<date>\d{4}-\d{2}-\d{2})(?:\s+\([^)]*\))?\*{0,2})"
    r"\s*:?\s*(?P<meta>.*?)\s*$"
)
BULLET = re.compile(r"^\s*[*+-]\s+")

note = os.environ["NOTE"].replace("\r", "").strip()
if not note:
    raise SystemExit("Empty message")

today = datetime.date.today()
path = pathlib.Path(f"{today.year}/{today:%Y-%m}.md")
raw = path.read_bytes().decode("utf-8") if path.exists() else ""
bom = "\ufeff" if raw.startswith("\ufeff") else ""
eol = "\r\n" if "\r\n" in raw else "\n"
lines = raw.lstrip("\ufeff").replace("\r\n", "\n").split("\n")

heads = [(i, m) for i, line in enumerate(lines) if (m := HEADING.match(line))]
start = next((i for i, m in heads if m["date"] == today.isoformat()), None)

command = note.lower()
editing = command == "undo" or command.startswith("fix:")

if start is None:
    if editing:
        raise SystemExit("No entry for today")
    start = next((i for i, m in heads if m["date"] > today.isoformat()), len(lines))
    lines[start:start] = [f"## **{today} ({today:%a})**: ", ""]

# today's section runs up to the next "## " heading
end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
bullets = [i for i in range(start + 1, end) if BULLET.match(lines[i])]

if editing:
    if not bullets:
        raise SystemExit("No bullet under today to change")
    if command == "undo":
        del lines[bullets[-1]]
    else:
        new = " ".join(note[4:].split())
        if not new:
            raise SystemExit("Nothing after fix:")
        lines[bullets[-1]] = f"* {new}"
elif command in STATUSES + ("office",):
    match = HEADING.match(lines[start])
    # keep other heading text, such as a holiday name; "office" clears the status
    words = [w for w in match["meta"].split() if w.lower() not in STATUSES]
    if command != "office":
        words.append(command)
    lines[start] = f"{match['head']}: {' '.join(words)}"
else:
    new = [f"* {BULLET.sub('', part).strip()}" for part in note.split("\n") if part.strip()]
    last = end - 1
    while last > start and not lines[last].strip():
        last -= 1
    if last == start:
        # first bullet of the day: keep one blank line under the heading
        stop = start + 2 if start + 1 < end and not lines[start + 1].strip() else start + 1
        lines[start + 1:stop] = [""] + new
    else:
        lines[last + 1:last + 1] = new

path.parent.mkdir(exist_ok=True)
path.write_bytes((bom + eol.join(lines)).encode("utf-8"))
