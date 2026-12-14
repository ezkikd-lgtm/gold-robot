import os
import requests

headers = {"User-Agent": "Mozilla/5.0"}

# الشموع من Yahoo
url = "https://query1.finance.yahoo.com/v8/finance/chart/GC=F?interval=15m&range=5d"
r = requests.get(url, headers=headers, timeout=20).json()
result = r["chart"]["result"][0]
q = result["indicators"]["quote"][0]
o, h, l, c = q["open"], q["high"], q["low"], q["close"]
rows = [(o[i], h[i], l[i], c[i]) for i in range(len(c)) if c[i]]
gc_price = result["meta"]["regularMarketPrice"]

# الثمن الحالي ديال السبوت بحال الشارت
spot = requests.get("https://api.gold-api.com/price/XAU", headers=headers, timeout=20).json()
price = float(spot["price"])

# الفرق بين العقد الآجل والسبوت، كنقصوه من كلشي
basis = gc_price - price
rows = [(a - basis, b - basis, d - basis, e - basis) for a, b, d, e in rows]

o1, h1, l1, c1 = rows[-2]
support = min(x[2] for x in rows[-30:-2])
resist = max(x[1] for x in rows[-30:-2])
closes = [x[3] for x in rows[-50:]]
ema = closes[0]
k = 2 / (50 + 1)
for x in closes[1:]:
    ema = x * k + ema * (1 - k)
trend_up = price > ema
zone = 3.0

if price > resist:
    msg = f"Or: {price:.2f}\nCassure de la résistance {resist:.2f}\nPas de vente contre la cassure"
elif price < support:
    msg = f"Or: {price:.2f}\nCassure du support {support:.2f}\nPas d'achat contre la cassure"
elif trend_up:
    tp = support + zone + zone * 2 * 1.5
    if price > tp:
        etat = "Prix déjà au-dessus du TP, attendre un repli vers la zone"
    elif support <= price <= support + zone:
        etat = "Prix dans la zone d'achat"
    else:
        etat = f"Attendre un repli de {price - (support + zone):.2f}$ vers la zone"
    plan = f"Zone d'achat: {support:.2f} - {support+zone:.2f}\nStop Loss: {support-zone:.2f}\nTake Profit: {tp:.2f}\n{etat}"
    msg = f"Or: {price:.2f}\nTendance: haussière\n\n{plan}"
else:
    tp = resist - zone - zone * 2 * 1.5
    if price < tp:
        etat = "Prix déjà sous le TP, attendre un rebond vers la zone"
    elif resist - zone <= price <= resist:
        etat = "Prix dans la zone de vente"
    else:
        etat = f"Attendre un rebond de {(resist - zone) - price:.2f}$ vers la zone"
    plan = f"Zone de vente: {resist-zone:.2f} - {resist:.2f}\nStop Loss: {resist+zone:.2f}\nTake Profit: {tp:.2f}\n{etat}"
    msg = f"Or: {price:.2f}\nTendance: baissière\n\n{plan}"

if trend_up and c1 > o1 and support <= price <= support + zone:
    msg = f"ACHAT OR\nEntrée: {price:.2f}\nStop Loss: {support-zone:.2f}\nTake Profit: {price+(price-support+zone)*1.5:.2f}\nLot: 0.01"
elif not trend_up and c1 < o1 and resist - zone <= price <= resist:
    msg = f"VENTE OR\nEntrée: {price:.2f}\nStop Loss: {resist+zone:.2f}\nTake Profit: {price-(resist-price+zone)*1.5:.2f}\nLot: 0.01"

print("spot", price, "gc", gc_price, "basis", basis, "ema", ema, "support", support, "resistance", resist)
if msg:
    token = "".join(os.environ["TELEGRAM_TOKEN"].split())
    chat = "".join(os.environ["TELEGRAM_CHAT_ID"].split())
    r2 = requests.post(f"https://api.telegram.org/bot{token}/sendMessage", data={"chat_id": chat, "text": msg}, timeout=20)
    print(r2.text)