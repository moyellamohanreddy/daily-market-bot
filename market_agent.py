import os
import sys
import traceback
import requests
from google import genai
from google.genai import types

PROMPT = """
Search trusted financial sources (NSE India, Yahoo Finance, Investing.com, MarketWatch) for the latest market data and return ONLY this exact format with no extra commentary:

*Dow Jones*
• Current: 
• Highest: 
• Lowest: 
• Change (%): (specify positive or negative)

*NASDAQ*
• Current: 
• Highest: 
• Lowest: 
• Change (%): (specify positive or negative)

*India VIX*
• Current: 
• Highest: 
• Lowest: 
• Change (%): (specify positive or negative)

*NSE India*
• Advances: 
• Declines: 
• Advance/Decline Ratio: 

*GIFT Nifty*
• Current: 
• Highest: 
• Lowest: 
• Change (%): (specify positive or negative)
"""

def write_summary(message):
    summary_file = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_file:
        with open(summary_file, "a", encoding="utf-8") as f:
            f.write(message + "\n")

def get_market_update():
    print("1. Initializing Gemini client...", flush=True)
    api_key = os.environ["GEMINI_API_KEY"].strip()
    client = genai.Client(api_key=api_key)
    
    print("2. Searching market data via Gemini...", flush=True)
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=PROMPT,
        config=types.GenerateContentConfig(
            tools=[{"google_search": {}}],
            temperature=0.0,
        ),
    )
    print("3. Data received from Gemini.", flush=True)
    return response.text

def send_telegram_message(text):
    print("4. Sending message to Telegram...", flush=True)
    bot_token = os.environ["TELEGRAM_BOT_TOKEN"].strip()
    chat_id = os.environ["TELEGRAM_CHAT_ID"].strip()
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    
    payload = {
        "chat_id": chat_id,
        "text": f"📊 Daily Market Update\n\n{text}"
    }
    res = requests.post(url, json=payload, timeout=30)
    if not res.ok:
        raise RuntimeError(f"Telegram API Error {res.status_code}: {res.text}")
    print("5. Telegram message sent!", flush=True)

if __name__ == "__main__":
    try:
        report = get_market_update()
        send_telegram_message(report)
        write_summary("### ✅ Market update sent successfully!")
    except Exception:
        err = traceback.format_exc()
        print(err, file=sys.stderr, flush=True)
        write_summary(f"### ❌ Script Error\n```text\n{err}\n```")
        sys.exit(1)
