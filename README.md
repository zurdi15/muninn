# Munnin

Munnin es un radar personal self-hosted para anticipar festivos, puentes, fechas clave y planes pendientes. Está pensado para una red local o privada, sin autenticación integrada.

## Puesta en marcha

```bash
cp .env.example .env
# Añade TELEGRAM_BOT_TOKEN y TELEGRAM_ALLOWED_CHAT_ID si quieres activar Telegram
docker compose up -d --build
```

La interfaz queda disponible en `http://localhost:8080` (o el puerto definido en `PORT`). La base de datos SQLite persiste en el volumen Docker `munnin-data`.

## Telegram

1. Crea un bot con `@BotFather`.
2. Pon el token en `.env`.
3. Usa `@userinfobot` o un mensaje temporal para conocer tu `chat_id` y define `TELEGRAM_ALLOWED_CHAT_ID`.
4. Reinicia `docker compose up -d`.

Los mensajes de texto se guardan automáticamente en el Inbox. Comandos disponibles: `/puentes`, `/pendientes`, `/ideas` y `/hoy`.

## Desarrollo local

Backend:

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

La API sincroniza festivos de Nager al arrancar y mensualmente, conserva festivos manuales y ejecuta las alertas diarias en `NOTIFICATION_HOUR` usando `Europe/Madrid`.
