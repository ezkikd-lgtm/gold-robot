import requests

def get_nasdaq_signal():
    url = "https://query1.finance.yahoo.com/v8/finance/chart/NQ=F?interval=15m&range=2d"
    r = requests.get(url, headers={"User-Agent":"Mozilla/5.0"}).json()
    closes = [c for c in r['chart']['result'][0]['indicators']['quote'][0]['close'] if c is not None]
    price = closes[-1]
    gains, losses = 0, 0
    for i in range(1, 15):
        d = closes[-i] - closes[-i-1]
        if d > 0: gains += d
        else: losses += -d
    rs = (gains/14) / (losses/14 or 1)
    rsi = round(100 - (100/(1+rs)), 2)
    ema50 = round(sum(closes[-50:])/50, 2)
    ema200 = round(sum(closes[-200:])/200, 2) if len(closes) >= 200 else ema50
    atr = round(sum([abs(closes[i]-closes[i-1]) for i in range(-14,0)])/14, 2)
    support = round(min(closes[-30:]), 2)
    resistance = round(max(closes[-30:]), 2)
    if price > ema50 and price > ema200 and 45 < rsi < 68:
        signal = "BUY"
        stop = round(price - atr*1.5, 2)
        tp1 = round(price + atr*1.5, 2)
        tp2 = round(price + atr*3, 2)
        reason = "فوق EMA50 و EMA200 - ترند صاعد"
    elif price < ema50 and price < ema200 and 32 < rsi < 55:
        signal = "SELL"
        stop = round(price + atr*1.5, 2)
        tp1 = round(price - atr*1.5, 2)
        tp2 = round(price - atr*3, 2)
        reason = "تحت EMA50 و EMA200 - ترند هابط"
    elif rsi < 30:
        signal = "BUY"
        stop = round(price - atr*1.5, 2)
        tp1 = round(price + atr*2, 2)
        tp2 = round(price + atr*3, 2)
        reason = "RSI تشبع بيعي"
    elif rsi > 75:
        signal = "SELL"
        stop = round(price + atr*1.5, 2)
        tp1 = round(price - atr*2, 2)
        tp2 = round(price - atr*3, 2)
        reason = "RSI تشبع شرائي"
    else:
        signal = "WAIT"
        stop = price
        tp1 = price
        tp2 = price
        reason = "غير واضح - تسنا افتتاح امريكا"
    return f"NAS100: {price} | RSI: {rsi} | EMA50: {ema50} | EMA200: {ema200} | Signal: {signal} | Entry: {price} | Stop: {stop} | TP1: {tp1} | TP2: {tp2} | {reason}"

if __name__ == "__main__":
    print(get_nasdaq_signal())