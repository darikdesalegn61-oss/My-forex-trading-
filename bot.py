import time
import requests

# ==========================================
# 🔑 የተረጋገጡ የ API ቁልፎች እና መለያዎች
# ==========================================
ALPHA_VANTAGE_KEY = "Y1QXHY6XJSDUJB4Q"
OPENROUTER_API_KEY = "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"
TELEGRAM_BOT_TOKEN = "8957507340:AAFhUo3vtq4oC1kys0HdCeY9eykZNo20FT4"
TELEGRAM_CHAT_ID = "8110641034"

def get_gold_market_data():
    """ከ Alpha Vantage የ 15 ደቂቃ የወርቅ (XAUUSD) ሻማዎችን መሳቢያ ክፍል"""
    url = f"https://www.alphavantage.co/query?function=FX_INTRADAY&from_symbol=XAU&to_symbol=USD&interval=15min&apikey={ALPHA_VANTAGE_KEY}"
    try:
        response = requests.get(url, timeout=20)
        data = response.json()
        time_series = data.get("Time Series FX (15min)", {})
        if not time_series:
            return None
        recent_candles = list(time_series.items())[:5]
        return [{"time": t, "open": v["1. open"], "high": v["2. high"], "low": v["3. low"], "close": v["4. close"]} for t, v in recent_candles]
    except:
        return None

def ask_qwen_ai_analyst(market_data):
    """SMC ስልትን ተጠቅሞ ዝቅተኛ Risk ያለው ትርፍ የሚያወጣው የ AI አእምሮ"""
    system_instruction = (
        "You are an elite institutional Forex trader specializing in Smart Money Concepts (SMC). "
        "Analyze the Gold (XAUUSD) data. Identify Order Blocks, FVG, and Liquidity. "
        "Rules: Only signal on high confirmation. If uncertain, say 'WAIT'. "
        "Format your response in Amharic using this template:\n"
        "DIRECTION: [BUY/SELL]\n"
        "ORDER TYPE: [e.g. BUY LIMIT]\n"
        "ENTRY: [Price]\n"
        "TP: [Price]\n"
        "SL: [Price]\n"
        "REASON: [Brief explanation]"
    )
    headers = {"Authorization": f"Bearer {OPENROUTER_API_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": "qwen/qwen-2.5-coder-32b-instruct:free",
        "messages": [{"role": "system", "content": system_instruction}, {"role": "user", "content": f"የወርቅ ዳታ: {market_data}"}]
    }
    try:
        response = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload, timeout=40)
        return response.json()['choices'][0]['message']['content']
    except:
        return None

def send_telegram_signal(message):
    """ሲግናሉን ወደ ስልክህ መላኪያ ክፍል"""
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {"chat_id": TELEGRAM_CHAT_ID, "text": f"🎯 **የ AI ፎሬክስ ፕሮፌሽናል ሲግናል** 🎯\n\n{message}", "parse_mode": "Markdown"}
    try:
        requests.post(url, json=payload, timeout=20)
    except:
        pass

def main_loop():
    """በየ 5 ደቂቃው ገበያውን የሚከታተለው ዋናው ሞተር"""
    print("🚀 የ AI ፎሬክስ ቦት ስራ ጀምሯል...")
    send_telegram_signal("🤖 የ AI ፎሬክስ ቦትህ በተሳካ ሁኔታ ስራ ጀምሯል። አሁን የወርቅን (GOLD) ገበያ መከታተል ጀምሬያለሁ!")
    while True:
        gold_data = get_gold_market_data()
        if gold_data:
            ai_decision = ask_qwen_ai_analyst(gold_data)
            if ai_decision and "WAIT" not in ai_decision.upper():
                send_telegram_signal(ai_decision)
        time.sleep(300)

if __name__ == "__main__":
    main_loop()
