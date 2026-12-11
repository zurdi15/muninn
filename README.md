<p align="center">
  <picture>
    <img src="docs/assets/logo.png" width="128" alt="Muninn raven logo" />
  </picture>
</p>

<h1 align="center">Muninn</h1>

<p align="center">
  Una memoria personal para recordar hoy lo que importa mañana.
</p>

<p align="center">
  <a href="https://github.com/zurdi15/muninn"><img src="https://img.shields.io/github/last-commit/zurdi15/muninn?color=10b981" alt="Last commit" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/zurdi15/muninn" alt="License" /></a>
  <a href="docker-compose.yml"><img src="https://img.shields.io/badge/Docker-ready-2496ED" alt="Docker ready" /></a>
</p>

Muninn es una aplicación web self-hosted de planificación proactiva. Sincroniza los festivos de la Comunidad de Madrid, detecta puentes, organiza planes e ideas y te avisa con antelación a través de Telegram. El nombre viene de uno de los cuervos de Odín, asociado al pensamiento y la memoria.

## Features

- **Memoria de seis meses** — festivos nacionales, autonómicos y locales de Madrid capital, con cuenta atrás y días libres consecutivos.
- **Detección de puentes** — identifica fines de semana largos y posibles puentes de cuatro días.
- **Inbox sin fricción** — pendientes, bonos y regalos con fecha de caducidad opcional.
- **Banco de ideas** — escapadas, restaurantes y planes para decidir más adelante.
- **Fechas clave** — cumpleaños, aniversarios, citas y otros hitos con fecha fija.
- **Notificaciones proactivas** — avisos a 60, 45, 30, 15 y 7 días, cruzados con planes pendientes.
- **Telegram bidireccional** — texto plano al bot para guardar ideas y comandos `/puentes`, `/pendientes`, `/ideas` y `/hoy`.
- **Sincronización automática** — Nager.Date al arrancar y mensualmente, con edición manual de festivos.
- **Dark-first** — interfaz minimalista, geométrica y optimizada para una red local o privada.

## Quick start

```bash
cp .env.example .env
```

Configura Telegram en `.env` si quieres activar el bot:

```dotenv
TELEGRAM_BOT_TOKEN=
TELEGRAM_ALLOWED_CHAT_ID=
NOTIFICATION_HOUR=09:30
TZ=Europe/Madrid
PORT=8080
```

Arranca la aplicación:

```bash
docker compose up -d --build
```

Abre [http://localhost:8080](http://localhost:8080). La base de datos SQLite persiste en el volumen Docker `muninn-data`.

## Telegram

1. Crea el bot con `@BotFather` y copia el token a `.env`.
2. Abre el bot desde tu cuenta y envíale `/start`; Telegram no permite que un bot inicie una conversación por sí solo.
3. Obtén tu identificador con `@userinfobot` y configúralo como `TELEGRAM_ALLOWED_CHAT_ID`.
4. Reinicia con `docker compose up -d`.

El botón **Probar Telegram** muestra el motivo exacto si Telegram rechaza el envío. Los mensajes de texto se guardan automáticamente en el Inbox.

## Architecture

```text
Browser → Nginx (static Vue + /api reverse proxy) → FastAPI
                                                   ├─ SQLite
                                                   ├─ APScheduler
                                                   ├─ Nager.Date
                                                   └─ Telegram polling bot
```

| Layer | Technology |
|---|---|
| Backend | Python 3.12+, FastAPI, SQLModel, SQLite |
| Scheduler | APScheduler, `Europe/Madrid` |
| Telegram | `python-telegram-bot` 21+ |
| Frontend | Vue 3, TypeScript, Vite, Tailwind CSS |
| Icons | Lucide Vue Next + raven rune mark |
| Deployment | Single Docker image, Docker Compose, Nginx |

## Development

Backend:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

The API syncs Nager.Date on startup and monthly, preserves manual Madrid holidays, seeds an empty database with realistic examples and runs daily proactive alerts at `NOTIFICATION_HOUR`.

## Data and privacy

Muninn supports single sign-on through any OpenID Connect provider (set the `OIDC_*` variables from `.env.example`). Without them it has no login, so run it only behind a private network or VPN. The Telegram token belongs only in the ignored local `.env`; never commit it.
