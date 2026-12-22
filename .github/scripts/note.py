"""Apply one Teams message to the work log in YYYY/YYYY-MM.md."""
import datetime
import os
import re

from worklog import BULLET, HEADING, STATUSES, log_path, previous_workday, send, today

HELP = "<br>".join([
    "<b>Work log bot</b>",
    "Start a new post in your notes channel for each message. Replies are ignored.",
    "",
    "<b>Add and correct</b>",
    "• any text: adds a task to today",
    "• same: copies the previous workday's tasks",
    "• fix: new text: replaces the day's last task",
    "• undo: removes the day's last task",
    "",
    "<b>Status</b>",
    "• wfh, onsite, off: sets the day's status",
    "• office: clears it",
    "",
    "<b>Other days</b> (put this in front)",
    "• tomorrow: task (next weekday)",
    "• 12/28: task, or 12/28 wfh",
    "• tomorrow: undo also works",
    "",
    "<b>Automatic messages</b> (weekdays, not on days off)",
    "• 09:00: today's and the previous workday's tasks",
    "• 17:00: a nudge if nothing was added today",
    "• any time: an alert if a run fails",
    "",
    "Your log is in a public repository. Leave out customer names and secrets.",
])

PREFIX = re.compile(
    r"^(?P<when>tomorrow|\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2})(?P<sep>\s*[:：]\s*|\s+)(?P<rest>.+)$",
    re.IGNORECASE | re.DOTALL,
)


def target(note, now):
    """Split off a leading date. Without a colon it only counts before a status."""
    match = PREFIX.match(note)
    if not match:
        return now, note
    rest = match["rest"].strip()
    if match["sep"].isspace() and rest.lower() not in STATUSES + ("office",):
        return now, note
    when = match["when"].lower()
    if when == "tomorrow":  # next weekday
        day = now + datetime.timedelta(days=1)
        while day.weekday() >= 5:
            day += datetime.timedelta(days=1)
        return day, rest
    try:
        if "-" in when:
            return datetime.date.fromisoformat(when), rest
        month, number = map(int, when.split("/"))
        day = datetime.date(now.year, month, number)
        if (now - day).days > 180:  # 1/5 sent in December means next year
            day = day.replace(year=now.year + 1)
        return day, rest
    except ValueError:
        return now, note


def main():
    note = os.environ["NOTE"].replace("\r", "").strip()
    if not note:
        raise SystemExit("Empty message")
    if note.lower() in ("help", "/help"):
        send(HELP)
        return
    day, note = target(note, today())

    path = log_path(day)
    raw = path.read_bytes().decode("utf-8") if path.exists() else ""
    bom = "\ufeff" if raw.startswith("\ufeff") else ""
    eol = "\r\n" if "\r\n" in raw else "\n"
    lines = raw.lstrip("\ufeff").replace("\r\n", "\n").split("\n") if raw else []

    heads = [(i, m) for i, line in enumerate(lines) if (m := HEADING.match(line))]
    start = next((i for i, m in heads if m["date"] == day.isoformat()), None)

    command = note.lower()
    editing = command == "undo" or command.startswith("fix:")

    if start is None:
        if editing:
            raise SystemExit(f"No entry for {day}")
        start = next((i for i, m in heads if m["date"] > day.isoformat()), len(lines))
        lines[start:start] = [f"## **{day} ({day:%a})**: ", ""]

    # the day's section runs up to the next "## " heading
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    bullets = [i for i in range(start + 1, end) if BULLET.match(lines[i])]

    def append(tasks):
        new = [f"* {task}" for task in tasks]
        last = end - 1
        while last > start and not lines[last].strip():
            last -= 1
        if last == start:
            # first bullet of the day: keep one blank line under the heading
            stop = start + 2 if start + 1 < end and not lines[start + 1].strip() else start + 1
            lines[start + 1:stop] = [""] + new
        else:
            lines[last + 1:last + 1] = new

    if editing:
        if not bullets:
            raise SystemExit(f"No bullet under {day} to change")
        if command == "undo":
            del lines[bullets[-1]]
        else:
            new = " ".join(note[4:].split())
            if not new:
                raise SystemExit("Nothing after fix:")
            lines[bullets[-1]] = f"* {new}"
    elif command == "same":
        source, tasks = previous_workday(day)
        have = {BULLET.sub("", lines[i]).strip() for i in bullets}
        missing = [task for task in tasks if task not in have]
        if not source:
            raise SystemExit("No earlier tasks to copy")
        if missing:
            append(missing)
    elif command in STATUSES + ("office",):
        match = HEADING.match(lines[start])
        # keep other heading text, such as a holiday name; "office" clears the status
        words = [w for w in match["meta"].split() if w.lower() not in STATUSES]
        if command != "office":
            words.append(command)
        lines[start] = f"{match['head']}: {' '.join(words)}"
    else:
        append([BULLET.sub("", part).strip() for part in note.split("\n") if part.strip()])

    path.parent.mkdir(exist_ok=True)
    path.write_bytes((bom + eol.join(lines)).encode("utf-8"))


if __name__ == "__main__":
    main()
