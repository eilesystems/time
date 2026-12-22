"""Shared helpers for the Teams work log bot."""
import datetime
import json
import os
import pathlib
import re
import urllib.request

STATUSES = ("wfh", "onsite", "off")
HEADING = re.compile(
    r"^(?P<head>##\s+\*{0,2}(?P<date>\d{4}-\d{2}-\d{2})(?:\s+\([^)]*\))?\*{0,2})"
    r"\s*:?\s*(?P<meta>.*?)\s*$"
)
BULLET = re.compile(r"^\s*[*+-]\s+")


def today():
    fixed = os.environ.get("BOT_TODAY")  # for testing only
    return datetime.date.fromisoformat(fixed) if fixed else datetime.date.today()


def log_path(day):
    return pathlib.Path(f"{day.year}/{day:%Y-%m}.md")


def sections(text):
    """Return {date: (status text, [tasks])} for one monthly file."""
    found, tasks = {}, None
    for line in text.lstrip("\ufeff").splitlines():
        if line.startswith("## "):
            match = HEADING.match(line)
            tasks = [] if match else None
            if match:
                found[datetime.date.fromisoformat(match["date"])] = (match["meta"], tasks)
        elif tasks is not None and BULLET.match(line):
            tasks.append(BULLET.sub("", line).strip())
    return found


def read_day(day):
    path = log_path(day)
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    return sections(text).get(day, ("", []))


def is_day_off(day, meta):
    return day.weekday() >= 5 or meta.lower() == "off" or "🎌" in meta


def previous_workday(day):
    """Latest earlier working day that has tasks, looking back up to 31 days."""
    for back in range(1, 32):
        earlier = day - datetime.timedelta(days=back)
        meta, tasks = read_day(earlier)
        if tasks and not is_day_off(earlier, meta):
            return earlier, tasks
    return None, []


def send(message):
    """Post to the Teams webhook flow."""
    url = os.environ.get("TEAMS_WEBHOOK_URL")
    if not url:
        raise SystemExit("TEAMS_WEBHOOK_URL secret is missing")
    request = urllib.request.Request(
        url,
        data=json.dumps({"text": message}).encode(),
        headers={"Content-Type": "application/json"},
    )
    urllib.request.urlopen(request, timeout=30)
