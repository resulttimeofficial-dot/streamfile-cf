import os
import mimetypes
from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from telethon import TelegramClient

API_ID = int(os.getenv("API_ID", "0"))
API_HASH = os.getenv("API_HASH", "")
BOT_TOKEN = os.getenv("BOT_TOKEN", "")
CHANNEL_ID = int(os.getenv("CHANNEL_ID", "0"))
STREAM_SECRET = os.getenv("STREAM_SECRET", "rajnishkumar")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "HEAD", "OPTIONS"],
    allow_headers=["*"],
)

client = TelegramClient("streamer_session", API_ID, API_HASH)

@app.on_event("startup")
async def startup_event():
    await client.start(bot_token=BOT_TOKEN)

@app.on_event("shutdown")
async def shutdown_event():
    await client.disconnect()

def verify_secret(request: Request):
    secret = request.headers.get("X-Stream-Secret") or request.query_params.get("secret")
    if secret != STREAM_SECRET:
        raise HTTPException(status_code=403, detail="Unauthorized")

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.get("/stream/{message_id}")
async def stream_file(message_id: int, request: Request, mode: str = "inline", _=Depends(verify_secret)):
    msg = await client.get_messages(CHANNEL_ID, ids=message_id)
    if not msg or not msg.file:
        raise HTTPException(status_code=404, detail="File not found in channel")

    file_size = msg.file.size
    file_name = msg.file.name or f"file_{message_id}{msg.file.ext or ''}"
    mime_type = msg.file.mime_type or mimetypes.guess_type(file_name)[0] or "application/octet-stream"

    range_header = request.headers.get("range")
    start = 0
    end = file_size - 1
    status_code = 200

    if range_header:
        range_val = range_header.strip().lower().replace("bytes=", "")
        parts = range_val.split("-")
        if parts[0]:
            start = int(parts[0])
        if len(parts) > 1 and parts[1]:
            end = int(parts[1])
        if start >= file_size or end >= file_size or start > end:
            raise HTTPException(status_code=416, detail="Range Not Satisfiable")
        status_code = 206

    content_length = end - start + 1
    chunk_size = 1024 * 1024  # 1 MB chunks

    async def file_iterator():
        bytes_remaining = content_length
        async for chunk in client.iter_download(msg.media, offset=start, request_size=chunk_size):
            if bytes_remaining <= 0:
                break
            if len(chunk) > bytes_remaining:
                yield chunk[:bytes_remaining]
                break
            yield chunk
            bytes_remaining -= len(chunk)

    headers = {
        "Content-Type": mime_type,
        "Content-Disposition": f'{mode}; filename="{file_name}"',
        "Accept-Ranges": "bytes",
        "Content-Length": str(content_length),
    }
    if status_code == 206:
        headers["Content-Range"] = f"bytes {start}-{end}/{file_size}"

    return StreamingResponse(file_iterator(), status_code=status_code, headers=headers)
