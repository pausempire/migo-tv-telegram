import os
from fastapi import FastAPI, Request, HTTPException
import httpx

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
    raise RuntimeError("حدد TELEGRAM_BOT_TOKEN و TELEGRAM_CHAT_ID كـ Environment Variables في Render")

TELEGRAM_API_URL = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"

app = FastAPI()


@app.get("/")
async def root():
    return {"status": "ok", "message": "Migo TV → Telegram is alive"}


@app.post("/tv-webhook")
async def tv_webhook(request: Request):
    raw_body = (await request.body()).decode().strip()

    # متوقع فورمات زي: BUY,TSLA,5,392.30
    parts = [p.strip() for p in raw_body.split(",")]
    if len(parts) < 4:
        raise HTTPException(status_code=400, detail=f"Bad body: {raw_body}")

    side, ticker, interval, price = parts[:4]

    msg = (
        "🚨 TradingView Alert\n"
        f"النوع: {side}\n"
        f"السهم: {ticker}\n"
        f"الفريم: {interval}\n"
        f"السعر: {price}"
    )

    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.post(
            TELEGRAM_API_URL,
            data={"chat_id": TELEGRAM_CHAT_ID, "text": msg},
        )
        r.raise_for_status()

    return {"status": "ok"}
    

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("migo_tv_telegram:app", host="0.0.0.0", port=8000)
