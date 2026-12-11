<p align="center">
  <img src="docs/assets/logo.png" width="96" alt="Muninn logo" />
</p>

<h1 align="center">Muninn</h1>

<p align="center">
  A personal memory, so today you remember what matters tomorrow.
</p>

<p align="center">
  <a href="https://github.com/zurdi15/muninn/tags"><img src="https://img.shields.io/github/v/tag/zurdi15/muninn?sort=semver&amp;label=release&amp;color=orange" alt="Release" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/zurdi15/muninn" alt="License" /></a>
</p>

Muninn is a self-hosted planner that remembers for you: it syncs the public holidays of Madrid, spots long weekends, keeps your pending things and ideas, and warns you ahead of time over Telegram. The name comes from one of Odin's ravens, the one that stands for memory. The interface is in Spanish. It ships as a single Docker image (FastAPI + SQLite + a Vue SPA behind Nginx).

## Features

- **Six months ahead** — national, regional and Madrid city holidays, with countdowns and consecutive days off.
- **Long-weekend detection** — finds long weekends and possible four-day bridges.
- **Frictionless inbox** — to-dos, vouchers and gifts, with an optional expiry date.
- **Idea bank** — getaways, restaurants and plans to decide on later.
- **Key dates** — birthdays, anniversaries, appointments and other fixed milestones.
- **Proactive alerts** — at 60, 45, 30, 15 and 7 days, matched against pending plans.
- **Two-way Telegram** — send the bot plain text to save an idea, or use `/puentes`, `/pendientes`, `/ideas` and `/hoy`.
- **Automatic holiday sync** — from Nager.Date on startup and monthly; manual edits are kept.
- **Single sign-on** — optional login through any OpenID Connect provider.

## Quick start

```bash
cp .env.example .env
docker compose up -d --build
```

Open `http://localhost:8080`. A new database is seeded with example data. The compose file is [docker-compose.yml](docker-compose.yml).

## Configuration

All settings are environment variables, read from `.env`.

| Variable | Default | Description |
|---|---|---|
| `PORT` | `8080` | Port published by the compose file |
| `TZ` | `Europe/Madrid` | Time zone |
| `NOTIFICATION_HOUR` | `09:30` | When the daily alerts are sent |
| `TELEGRAM_BOT_TOKEN` | — | Token from `@BotFather`; leave empty to disable the bot |
| `TELEGRAM_ALLOWED_CHAT_ID` | — | The only chat the bot answers to |
| `OIDC_ISSUER` | — | OpenID Connect issuer URL; leave empty to disable login |
| `OIDC_CLIENT_ID` | — | Client id registered in the provider |
| `OIDC_CLIENT_SECRET` | — | Client secret |
| `SESSION_SECRET` | — | Random string that signs the session cookie (`openssl rand -hex 32`) |
| `PUBLIC_URL` | — | External URL of the app; the redirect URI is `<PUBLIC_URL>/api/auth/callback` |
| `OIDC_LOGOUT_URL` | — | Where signing out goes, to end the provider session too (Authelia: `https://<authelia>/logout?rd=<PUBLIC_URL>`) |

### Data

The SQLite database lives in the `muninn-data` volume, mounted at `/data`. Stop the container before copying it.

### Reverse proxy & authentication

Sign-in is optional and goes through OpenID Connect (the `OIDC_*` variables). Without it Muninn **has no login**, so run it only on a private network or VPN.

## Telegram

1. Create the bot with `@BotFather` and put the token in `.env`.
2. Open the bot from your account and send `/start`: Telegram does not let a bot start a conversation.
3. Get your id from `@userinfobot` and set it as `TELEGRAM_ALLOWED_CHAT_ID`.
4. Restart with `docker compose up -d`.

The **Probar Telegram** button shows the exact reason when Telegram rejects a message.

## Development

Requirements: Python 3.12+ and Node 22+.

```bash
cd backend && python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
cd .. && uvicorn backend.main:app --reload     # API
cd frontend && npm install && npm run dev      # frontend
```

```
backend/    FastAPI · SQLModel · SQLite · APScheduler · python-telegram-bot
frontend/   Vue 3 · Vite · TypeScript · Tailwind 4 · [Audhumla](https://github.com/zurdi15/audhumla) (muninn theme)
nginx/      serves the SPA and proxies /api
Dockerfile  multi-stage: frontend build → python runtime with nginx
```

Frontend tests: `cd frontend && npm test` (`npm run build` includes the token guards).

## License

MIT — see [LICENSE](LICENSE).
