# Streamfile CF (800MB+ Ready)

Cloudflare Worker + MTProto (Telethon) Streaming Setup.

## 1. Cloudflare Worker Setup (`worker.js`)
1. `worker.js` mein ye values update karein:
   - `BOT_TOKEN` (@BotFather se naya token)
   - `BOT_OWNER` (aapka Telegram ID)
   - `BOT_CHANNEL` (channel ID `-100...`, bot admin hona chahiye)
   - `BACKEND_URL` (MTProto backend ka HTTPS URL)
   - `STREAM_SECRET` (backend ke `STREAM_SECRET` se match hona chahiye)
2. GitHub repo par upload karein (ya seedha Cloudflare Workers mein `worker.js` paste karein).
3. Deploy hone ke baad open karein: `https://YOUR-WORKER.workers.dev/registerWebhook`

## 2. MTProto Backend Setup (`backend/` folder)
Kyunki Cloudflare Workers seedha Telegram official Bot API se 20MB+ download nahi kar sakta, `backend/` folder ko Render/Railway/Koyeb/VPS par deploy karein aur ye Environment Variables set karein:
- `API_ID` (my.telegram.org se)
- `API_HASH` (my.telegram.org se)
- `BOT_TOKEN` (@BotFather se)
- `CHANNEL_ID` (`-100...`)
- `STREAM_SECRET` (`worker.js` se match karein)
