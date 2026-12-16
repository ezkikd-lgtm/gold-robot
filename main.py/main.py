import os
import requests

headers = {"User-Agent": "Mozilla/5.0"}

# NASDAQ - NQ=F
url = "https://query1.finance.yahoo.com/v8/finance/chart/NQ=F?interval=15m&range=5d"
r = requests.get(url, headers=headers, timeout=20).json()
result = r["chart"]["result"][0]
q = result["indicators"]["quote"][0]
o, h, l, c = q["open"], q["high"], q["low"], q["close"]
rows = [(o[i], h[i], l[i], c[i]) for i in range(len(c)) if c[i]]
price = result["meta"]["regularMarketPrice"]

o1, h1, l1, c1 = rows[-2]

# دعم ومقاومة - بنفس طريقة الدهب ديالك
lows = []
highs = []
for i in range(2, len(rows) - 2):
    if rows[i][2] < rows[i-1][2] and rows[i][2] < rows[i-2][2] and rows[i][2] < rows[i+1][2] and rows[i][2] < rows[i+2][2]:
        lows.append(rows[i][2])
    if rows[i][1] > rows[i-1][1] and rows[i][1] > rows[i-2][1] and rows[i][1] > rows[i+1][1] and rows[i][1] > rows[i+2][1]:
        highs.append(rows[i][1])

supports = [x for x in lows[-20:] if x < price - 10]
resists = [x for x in highs[-20:] if x > price + 10]
support = max(supports) if supports else min(x[2] for x in rows[-12:])
resist = min(resists) if resists else max(x[1] for x in rows[-12:])

# EMA 50 - ترند ناسداك
closes = [x[3] for x in rows[-50:]]
ema = closes[0]
k = 2 / (50 + 1)
for x in closes[1:]:
    ema = x * k + ema * (1 - k)
trend_up = price > ema

# عبار ناسداك بوحدو
zone = 50.0
buffer = 30.0

if trend_up:
    entry = support + zone / 2
    sl = support - buffer
    tp = resist
    risk = entry - sl
    reward = tp - entry
    rr = reward / risk if risk > 0 else 0
    if rr < 1.5:
        msg = f"NASDAQ: {price:.2f}\nTendance: haussiere\nPas de trade: risque {risk:.2f} pour gain {reward:.2f} (ratio {rr:.2f})\nSupport: {support:.2f} / Resistance: {resist:.2f}\nAttendre une meilleure zone"
    else:
        if support <= price <= support + zone:
            etat = "Prix dans la zone d'achat"
        else:
            etat = f"Attendre un repli de {price - (support + zone):.2f} vers la zone"
        msg = f"NASDAQ: {price:.2f}\nTendance: haussiere\n\nZone d'achat: {support:.2f} - {support+zone:.2f}\nStop Loss: {sl:.2f}\nTake Profit: {tp:.2f}\nRisque: {risk:.2f} / Gain: {reward:.2f} (ratio {rr:.2f})\n{etat}"
        if c1 > o1 and support <= price <= support + zone:
            msg = f"ACHAT NASDAQ\nEntree: {price:.2f}\nStop Loss: {sl:.2f}\nTake Profit: {tp:.2f}\nRatio: {rr:.2f}\nLot: 0.01"
else:
    entry = resist - zone / 2
    sl = resist + buffer
    tp = support
    risk = sl - entry
    reward = entry - tp
    rr = reward / risk if risk > 0 else 0
    if rr < 1.5:
        msg = f"NASDAQ: {price:.2f}\nTendance: baissiere\nPas de trade: risque {risk:.2f} pour gain {reward:.2f} (ratio {rr:.2f})\nSupport: {support:.2f} / Resistance: {resist:.2f}\nAttendre une meilleure zone"
    else:
        if resist - zone <= price <= resist:
            etat = "Prix dans la zone de vente"
        else:
            etat = f"Attendre un rebond de {(resist - zone) - price:.2f} vers la zone"
        msg = f"NASDAQ: {price:.2f}\nTendance: baissiere\n\nZone de vente: {resist-zone:.2f} - {resist:.2f}\nStop Loss: {sl:.2f}\nTake Profit: {tp:.2f}\nRisque: {risk:.2f} / Gain: {reward:.2f} (ratio {rr:.2f})\n{etat}"
        if c1 < o1 and resist - zone <= price <= resist:
            msg = f"VENTE NASDAQ\nEntree: {price:.2f}\nStop Loss: {sl:.2f}\nTake Profit: {tp:.2f}\nRatio: {rr:.2f}\nLot: 0.01"

print("price", price, "ema", ema, "support", support, "resistance", resist)
if msg:
    token = "".join(os.environ["TELEGRAM_TOKEN"].split())
    chat = "".join(os.environ["TELEGRAM_CHAT_ID"].split())
    r2 = requests.post(f"https://api.telegram.org/bot{token}/sendMessage", data={"chat_id": chat, "text": msg}, timeout=20)
    print(r2.text)