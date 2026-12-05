# Bhumika Music

A Telegram group voice & video chat music streaming bot built with Python, Pyrogram (`kurigram`), `py-tgcalls`, `yt-dlp`, and MongoDB.

## Quick Deploy (Railway / Docker / VPS)

1. Push this repository to a **private** GitHub repository.
2. Set the required environment variables (see `sample.env`):
   - `API_ID`, `API_HASH`
   - `BOT_TOKEN`
   - `MONGO_URL` (or `MONGO_DB_URI`)
   - `LOGGER_ID`
   - `OWNER_ID`
   - `SESSION` (or `SESSION1`)
   - Optional: `SUPPORT_CHANNEL`, `SUPPORT_CHAT`, `SOURCE_URL`, `COOKIES_URL`
3. Deploy via `Dockerfile` (Railway / Heroku container) or run `bash setup && bash start` on an Ubuntu VPS.
