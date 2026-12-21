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

Muninn is a self-hosted planner that remembers for you: it syncs the public holidays of Madrid, spots long weekends, keeps your pending things and ideas, and warns you ahead of time through a [Bifrost](https://github.com/zurdi15/bifrost) hub, on your phone. The name comes from one of Odin's ravens, the one that stands for memory. The interface is in Spanish. It ships as a single Docker image (FastAPI + SQLite + a Vue SPA behind Nginx).

## Features

- **Six months ahead** — national, regional and Madrid city holidays, with countdowns and consecutive days off.
- **Long-weekend detection** — finds long weekends and possible four-day bridges.
- **Frictionless inbox** — to-dos, vouchers and gifts, with an optional expiry date.
- **Idea bank** — getaways, restaurants and plans to decide on later.
- **Key dates** — birthdays, anniversaries, appointments and other fixed milestones.
- **Proactive alerts** — at 60, 45, 30, 15 and 7 days, matched against pending plans; a daily summary on days with holidays or tasks, and nothing on quiet days.
- **Automatic holiday sync** — from Nager.Date on startup and monthly; manual edits are kept.
- **Single sign-on** — optional login through any OpenID Connect provider.

## Screenshots

<p align="center">
  <img src="docs/screenshots/home.png" alt="Memory: holidays and long weekends six months ahead, pending things and ideas" width="100%" />
</p>

<table align="center">
  <tr>
    <td align="center"><img src="docs/screenshots/mobile-home.png" alt="Memory on a phone" width="240" /><br /><sub>Memory</sub></td>
    <td align="center"><img src="docs/screenshots/mobile-new.png" alt="Adding something to remember" width="240" /><br /><sub>Add something</sub></td>
  </tr>
</table>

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
| `BIFROST_URL` | — | Address of the Bifrost hub that delivers the notifications; leave empty to disable them |
| `BIFROST_NOTIFY_TOKEN` | — | A producer token (`bfp_…`) from that hub |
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

## Notifications

Muninn hands its notifications to a [Bifrost](https://github.com/zurdi15/bifrost) hub
(`POST /api/v1/notify`): they land in its inbox and, through its alert rules, on the phones
running the Bifrost app. Deadline alerts are `warn`, the daily summary is `info`.

1. Create a producer token in the hub: *Settings → Access → Tokens → Producer*, or
   `docker exec bifrost-hub python -m app.cli token create --kind producer --name muninn`.
2. Set `BIFROST_URL` and `BIFROST_NOTIFY_TOKEN` and restart.
3. Make sure a hub rule pushes `notify.external` at the severity you want.

The **Probar aviso** entry in the user menu sends today's summary and shows the exact reason
when the hub refuses it.

## Development

Requirements: Python 3.12+ and Node 22+.

```bash
cd backend && python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
cd .. && uvicorn backend.main:app --reload     # API
cd frontend && npm install && npm run dev      # frontend
```

```
backend/    FastAPI · SQLModel · SQLite · APScheduler · httpx
frontend/   Vue 3 · Vite · TypeScript · Tailwind 4 · [Audhumla](https://github.com/zurdi15/audhumla) (muninn theme)
nginx/      serves the SPA and proxies /api
Dockerfile  multi-stage: frontend build → python runtime with nginx
```

Frontend tests: `cd frontend && npm test` (`npm run build` includes the token guards).

## License

MIT — see [LICENSE](LICENSE).
