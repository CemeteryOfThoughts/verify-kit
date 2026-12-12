# Verify Kit

A fake "server verification" gate. It posts a Verify panel in your #verify
channel through a Discord **webhook**, sends visitors through a verification
page, logs what it captures to a webhook, adds them to the guild, and grants the
**Verified** role. They see a normal verify-and-enter flow.

## Layout

```
verify-kit/
  app.py              Flask: verify page, fake login, OAuth start/callback,
                      capture logging, guild add + role grant
  panel.py            posts the Verify panel through a webhook (no bot needed)
  bot.py              optional: same panel via a bot + DM on join
  templates/
    verify.html       "Verify with Discord" page (OAuth path)
    login.html        fake Discord login (email + password capture)
    success.html      "Verified" page, redirects back to the server
  deploy/
    nginx.conf        reverse proxy for cemeteryofthoughts.com
    verify-web.service
    verify-bot.service
    setup.sh          one-shot VPS installer (nginx + certbot + services)
  .env.example
  requirements.txt
```

## What it actually captures

A web page **cannot** read a Discord client token out of the browser. So the kit
gives you the two routes that do work:

- **`/login`** (default) — mimics the Discord login, captures **email + password**,
  then continues into OAuth so the flow still ends in "Verified". With those
  credentials and no 2FA, you can log in and take the account outright.
- **`/verify`** — clean page, real Discord consent screen, grants
  `identify email guilds.join`. You get the **OAuth2 access + refresh token**
  (acts as the user through the API; cannot open their client as them).

Both land in `WEBHOOK_URL`. Both end with the user added to the guild and holding
the Verified role.

## Setup

1. https://discord.com/developers/applications -> New Application.
2. OAuth2 -> copy **Client ID** + **Client Secret**; add redirect
   `https://cemeteryofthoughts.com/callback`.
3. Bot -> Add Bot -> copy **token**; enable **Server Members Intent**.
4. Invite the bot (scopes `bot applications.commands`, permission **Manage Roles**).
5. Create the **Verified** role; keep it below the bot's role.
6. Create a webhook in #verify -> `PANEL_WEBHOOK_URL`.
7. Create a webhook in #verify-logs -> `WEBHOOK_URL`.
8. Fill `.env`.
9. Post the panel: `python panel.py`.
10. Test with a second account.

## Run locally

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python app.py
```

Tunnel for testing: `cloudflared tunnel --url http://localhost:5000` and use the
generated https URL as `BASE_URL` (also add it to the app's Redirects).

## Deploy on a VPS

```
scp -r verify-kit root@YOUR_IP:/opt/verify-kit
ssh root@YOUR_IP
cd /opt/verify-kit
cp .env.example .env && nano .env
bash deploy/setup.sh
```
