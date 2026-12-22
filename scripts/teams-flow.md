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

## Troubleshooting

1. Flow run history: did the flow run, and did every step succeed?
2. Repository **Actions** tab: did **Daily note** run, followed by **Update iCloud**?

This repository is public, so every note posted is publicly visible.
The words "remote", "leave" or "holiday" in a note can change how the calendar shows that day.
