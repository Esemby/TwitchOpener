# TwitchOpener

Checks a Gmail label for unread notifications and opens the Twitch channel
named in the first word of each email subject.

## Files

- `twitch_opener.sh` — entrypoint; loads `twitch_opener.cfg` and opens the channels
- `twitch_opener.py` — IMAP reader; prints one channel per unread message
- `twitch_opener.cfg` — local settings and credentials; never committed
- `twitch_opener.cfg.template` — copy this to `twitch_opener.cfg` and fill it in
- `twitch_opener.log` — runtime output; never committed

## Setup

1. Enable IMAP in Gmail: Settings → See all settings → Forwarding and POP/IMAP.
2. Create a 16-character app password: Google Account → Security → 2-Step
   Verification → App Passwords.
3. Copy the template and restrict access to the real config:

   ```sh
   cp twitch_opener.cfg.template twitch_opener.cfg
   chmod 600 twitch_opener.cfg
   ```

4. Edit `twitch_opener.cfg` and set `GMAIL_USER`, `GMAIL_APP_PASSWORD`,
   `GMAIL_LABEL`, `MARK_AS_READ` and `BROWSER_CMD`.

Run it with `./twitch_opener.sh`.

## Scheduling

Example crontab entry, logging to the ignored `twitch_opener.log`:

```cron
*/5 * * * * /home/esemby/Development/bash_projects/twitch_opener/twitch_opener.sh >> /home/esemby/Development/bash_projects/twitch_opener/twitch_opener.log 2>&1
```
