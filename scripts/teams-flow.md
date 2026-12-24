# Teams work log bot

Post in a private Teams channel to update `YYYY/YYYY-MM.md`, and get reminders and alerts in the Flow bot chat.

## How it fits together

| Direction | Path |
|---|---|
| Notes | Teams channel -> Power Automate -> `repository_dispatch` `daily-note` -> `note.py` -> work log -> Update iCloud |
| Reminders | Scheduled flow -> `repository_dispatch` `daily-reminder` -> `reminder.py` -> webhook flow -> Flow bot chat |
| Help and alerts | GitHub Actions -> webhook flow -> Flow bot chat |

## Files

| File | Purpose |
|---|---|
| `.github/workflows/daily-note.yml` | Saves a note, starts the calendar workflow, reports failures |
| `.github/workflows/daily-reminder.yml` | Morning message and evening nudge |
| `.github/scripts/note.py` | Reads each command and edits the log |
| `.github/scripts/reminder.py` | Builds the reminder messages |
| `.github/scripts/worklog.py` | Shared helpers |
| `.github/scripts/notify.py` | Failure alert |
| `.github/scripts/confirm.py` | Confirmation after a note is saved |

## Accounts and secrets

- Power Automate: the work account that owns the Teams team.
- GitHub connector in the flows: `shiba23115`.
- Repository owner: `eilesystems` (needed to manage secrets).
- Actions secret `TEAMS_WEBHOOK_URL`: the URL from the webhook flow. Anyone who has it can trigger the flow, so never commit or share it.

- Optional Actions secret `TEAMS_CHANNEL_URL`: the notes channel link (channel **...** menu, copy the link). Adds a link to the 09:00 and 17:00 messages.

## Power Automate flows

All are made at https://make.powerautomate.com.

### 1. Notes (channel to GitHub)

1. **Create from blank**, automated cloud flow.
2. Trigger: **When a new channel message is added**. Pick the team and notes channel (private, Posts layout).
3. **Html to text** (Content Conversion). Content: **Message body content**.
4. **Create a repository dispatch event** (GitHub): owner `eilesystems`, repository `time`, event name `daily-note`, payload typed into the box:

   ```json
   { "note": "@{trim(body('Html_to_text'))}" }
   ```

### 2. Bot messages (GitHub to chat)

1. **Create > Instant cloud flow**.
2. Trigger: **When a Teams webhook request is received**. Who can trigger: **Anyone**.
3. **Post message in a chat or channel**: Flow bot, Chat with Flow bot, your work email. Message (fx): `triggerBody()?['text']`.
4. Save, copy the HTTP URL and store it as `TEAMS_WEBHOOK_URL` under **Settings > Secrets and variables > Actions**.

### 3. Morning reminder (09:00)

1. **Create > Scheduled cloud flow**, repeating every 1 week.
2. Recurrence: Monday to Friday, time zone (UTC+09:00) Osaka, Sapporo, Tokyo, hour `9`, minute `0`.
3. **Create a repository dispatch event**: owner `eilesystems`, repository `time`, event name `daily-reminder`, payload `{}`.

### 4. Evening nudge (17:00)

A copy of flow 3 (**Save as**, then turn it on) with hour `17` and payload:

```json
{ "mode": "evening" }
```

## Commands

Start a new post for each message. Replies are ignored.

| Message | Result |
|---|---|
| any text | Adds a bullet under today (one per line) |
| `same` | Copies the previous workday's tasks, skipping ones already there |
| `fix: new text` | Replaces the day's last bullet |
| `undo` | Removes the day's last bullet |
| `wfh`, `onsite`, `off` | Sets the day's status |
| `office` | Clears the status |
| `tomorrow: task` | Adds to the next weekday |
| `12/28: task`, `12/28 wfh` | Adds to or sets another date |
| `help` or `/help` | Sends the instructions to the Flow bot chat |

- `fix:` and `undo` also act on bullets typed by hand.
- Before a task, a date needs a colon. Without one, only a status (such as `wfh`) is read as dated.
- `same` replies **Nothing changed** when there is nothing new to copy.

## Automatic messages

Sent on weekdays, but not on `off` days or holidays marked 🎌.

- 09:00: today's tasks and the previous workday's tasks.
- 17:00: a nudge, only if no task was added today.
- After each note: **Saved** (or **Nothing changed**) with that day's tasks.
- Any time: an alert with a link when a run fails.

## Troubleshooting

| Symptom | Check |
|---|---|
| Note not saved | Flow 1 run history, then the **Daily note** run under **Actions** |
| Calendar not updated | The **Update iCloud** run |
| Run is green but no chat message | Flow 2 run history. An evening run stays silent if a task was added |
| Run is red | Open the failed step. Check that `TEAMS_WEBHOOK_URL` is set |
| No reminder | Flow 3 or 4 is turned on, and its run history |
| Flows stop working | Sign in again to the Teams and GitHub connections |

A note usually takes a few minutes, because the channel trigger checks periodically.

## Good to know

- This repository is public, so every note is publicly visible. Leave out customer names and secrets.
- The words "remote", "leave" or "holiday" in a note can change how the calendar shows that day.
- The flows belong to one work account and stop if that account is closed.
