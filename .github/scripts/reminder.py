"""Morning prompt, or an evening nudge if nothing was added today."""
import html
import os
import subprocess

from worklog import is_day_off, log_path, previous_workday, read_day, sections, send, today


def added_today(day, tasks):
    """Tasks that were not there at midnight (needs full Git history)."""
    before = subprocess.run(
        ["git", "rev-list", "-1", f"--before={day}T00:00:00+09:00", "HEAD"],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    old = subprocess.run(
        ["git", "show", f"{before}:{log_path(day).as_posix()}"],
        capture_output=True, encoding="utf-8",
    ).stdout if before else ""
    earlier = sections(old or "").get(day, ("", []))[1]
    return [task for task in tasks if task not in earlier]


def listing(tasks):
    return [f"• {html.escape(task)}" for task in tasks] or ["Nothing logged."]


def channel_link():
    """A clickable link to the notes channel, if its secret is set."""
    url = os.environ.get("TEAMS_CHANNEL_URL", "").strip()
    return f'<br><a href="{html.escape(url)}">Open your notes channel</a>' if url else ""


def main():
    day = today()
    meta, tasks = read_day(day)
    if is_day_off(day, meta):
        return  # weekend, day off or holiday: stay quiet

    if os.environ.get("MODE") == "evening":
        if added_today(day, tasks):
            return
        send("Nothing has been added to today's log yet. Post your tasks in your notes channel, or send <b>same</b>." + channel_link())
        return

    status = f", {meta}" if meta else ""
    body = [f"<b>{html.escape(f'Good morning. {day:%Y-%m-%d (%a)}{status}')}</b>", "Today:"]
    body += listing(tasks)
    previous, earlier = previous_workday(day)
    if previous:
        body += [f"Previous workday ({previous:%a %m/%d}):"] + listing(earlier)
    body.append("What are you working on today? Post each task in your notes channel, or send <b>same</b>.")
    send("<br>".join(body) + channel_link())


if __name__ == "__main__":
    main()
