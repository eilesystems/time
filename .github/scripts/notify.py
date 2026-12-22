"""Tell me in Teams that a bot run failed."""
import html
import os

from worklog import send

if os.environ.get("TEAMS_WEBHOOK_URL"):
    lines = [f"<b>{html.escape(os.environ['WHAT'])} failed.</b>"]
    if os.environ.get("NOTE"):
        lines.append("Message: " + html.escape(os.environ["NOTE"]))
    lines.append(f'<a href="{os.environ["RUN_URL"]}">Open the run</a>')
    send("<br>".join(lines))
