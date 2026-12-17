import os, yfinance as yf, requests, pandas as pd

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN") or os.getenv("TELEGRAM_TOKEN")
CHAT = os.getenv("TELEGRAM_CHAT_ID")

def send(msg):
    requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage",
    json={"chat_id": CHAT, "text": msg}, timeout=15)

df = yf.download("GC=F", period="2d", interval="1h", auto_adjust=True)
if df.empty:
    send("⚠️ GOLD: ما قدرتش نجيب البيانات")
    raise SystemExit

close = df["Close"].iloc[:,0] if hasattr(df["Close"], "iloc") else df["Close"]
price = float(close.iloc[-1])
ema20 = float(close.ewm(span=20).mean().iloc[-1])
ema50 = float(close.ewm(span=50).mean().iloc[-1])

delta = close.diff()
gain = delta.clip(lower=0).rolling(14).mean()
loss = -delta.clip(upper=0).rolling(14).mean()
rsi = float(100 - (100/(1+gain.iloc[-1]/max(loss.iloc[-1],0.0001))))

support = float(close.tail(24).min())
resistance = float(close.tail(24).max())

if price > ema50 and rsi < 70:
    sig = "🟢 BUY GOLD"
elif price < ema50 and rsi > 30:
    sig = "🔴 SELL GOLD"
else:
    sig = "⚪ HOLD - ما تدخليش"

msg = f"""{sig}
سعر الذهب: {price:.1f}
RSI: {rsi:.1f} | EMA50: {ema50:.1f}
🟩 دعم: {support:.1f}
🟥 مقاومة: {resistance:.1f}
"""
send(msg)
print(msg)
