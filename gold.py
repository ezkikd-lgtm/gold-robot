import os
import requests

url = "https://query1.finance.yahoo.com/v8/finance/chart/GC=F?interval=15m&range=5d"
r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=20).json()
q = r["chart"]["result"][0]["indicators"]["quote"][0]
o, h, l, c = q["open"], q["high"], q["low"], q["close"]
rows = [(o[i], h[i], l[i], c[i]) for i in range(len(c)) if c[i]]
o1, h1, l1, c1 = rows[-2]
support = min(x[2] for x in rows[-30:-2])
resist = max(x[1] for x in rows[-30:-2])
closes = [x[3] for x in rows[-50:]]
ema = closes[0]
k = 2 / (50 + 1)
for x in closes[1:]:
    ema = x * k + ema * (1 - k)
trend_up = c1 > ema
zone = 3.0
if c1 > resist:
    msg = f"Or: {c1:.2f}\nCassure de la résistance {resist:.2f}\nPas de vente contre la cassure"
elif c1 < support:
    msg = f"Or: {c1:.2f}\nCassure du support {support:.2f}\nPas d'achat contre la cassure"
elif trend_up:
    plan = f"Zone d'achat: {support:.2f} - {support+zone:.2f}\nStop Loss: {support-zone:.2f}\nTake Profit: {support+zone+zone*2*1.5:.2f}"
    msg = f"Or: {c1:.2f}\nTendance: haussière\n\n{plan}"
else:
    plan = f"Zone de vente: {resist-zone:.2f} - {resist:.2f}\nStop Loss: {resist+zone:.2f}\nTake Profit: {resist-zone-zone*2*1.5:.2f}"
    msg = f"Or: {c1:.2f}\nTendance: baissière\n\n{plan}"
if trend_up and c1 > o1 and support <= c1 <= support + zone:
    msg = f"ACHAT OR\nEntrée: {c1:.2f}\nStop Loss: {support-zone:.2f}\nTake Profit: {c1+(c1-support+zone)*1.5:.2f}\nLot: 0.01"
elif not trend_up and c1 < o1 and resist - zone <= c1 <= resist:
    msg = f"VENTE OR\nEntrée: {c1:.2f}\nStop Loss: {resist+zone:.2f}\nTake Profit: {c1-(resist-c1+zone)*1.5:.2f}\nLot: 0.01"
print("price", c1, "ema", ema, "support", support, "resistance", resist)
if msg:
    token = "".join(os.environ["TELEGRAM_TOKEN"].split())
    chat = "".join(os.environ["TELEGRAM_CHAT_ID"].split())
    r2 = requests.post(f"https://api.telegram.org/bot{token}/sendMessage", data={"chat_id": chat, "text": msg}, timeout=20)
    print(r2.text)
