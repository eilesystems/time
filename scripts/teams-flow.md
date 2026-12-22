# Teams to work log

Post in a private Teams channel and the note is added to today's entry in `YYYY/YYYY-MM.md`.

Teams channel -> Power Automate -> GitHub `repository_dispatch` -> `daily-note.yml` -> work log -> iCloud calendar workflow

## Create the flow

1. Sign in to https://make.powerautomate.com with the work account that owns the Teams team.
2. Choose **Create from blank** and create an automated cloud flow.
3. Trigger: **When a new channel message is added** (Microsoft Teams). Select the team and the notes channel (private, Posts layout).
4. Add action: **Html to text** (Content Conversion). Content: **Message body content** from the trigger.
5. Add action: **Create a repository dispatch event** (GitHub). Sign in as `shiba23115`.
   - Repository Owner: `komorebidev`
   - Repository Name: `time`
   - Event Name: `daily-note`
   - Payload, typed directly into the box:

     ```json
     { "note": "@{trim(body('Html_to_text'))}" }
     ```
6. **Save**, post a test message and wait about 3 minutes.

## Use

Start a new post for each message. Replies are ignored.

| Message | Result |
|---|---|
| any text | Adds a bullet under today |
| `fix: new text` | Replaces today's last bullet |
| `undo` | Removes today's last bullet |
| `wfh`, `onsite`, `off` | Sets today's status |
| `office` | Clears the status |
| `help` or `/help` | Sends this list to your Flow bot chat |
| `same` | Copies the previous workday's tasks into today |
| `tomorrow: task` | Adds to the next weekday |
| `12/28: task`, `12/28 wfh` | Adds to or sets another date |

## Reminders and failure alerts

Messages arrive in your Flow bot chat. Type replies in the notes channel.

1. Automated flow: trigger **When a Teams webhook request is received** (Anyone), then **Post message in a chat or channel** (Flow bot, Chat with Flow bot, your email). Message: `triggerBody()?['text']`.
2. Add the trigger URL as the repository secret `TEAMS_WEBHOOK_URL`. Never commit the URL.
3. Two scheduled flows, Monday to Friday, time zone (UTC+09:00) Tokyo, each with **Create a repository dispatch event** and event name `daily-reminder`:
   - 09:00, payload `{}`
   - 17:00, payload `{ "mode": "evening" }`

Weekends, `off` days and holidays marked 🎌 are skipped.

## Troubleshooting

1. Flow run history: did the flow run, and did every step succeed?
2. Repository **Actions** tab: did **Daily note** run, followed by **Update iCloud**?

This repository is public, so every note posted is publicly visible.
The words "remote", "leave" or "holiday" in a note can change how the calendar shows that day.
