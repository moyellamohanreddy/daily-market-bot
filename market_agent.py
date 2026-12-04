import os
import requests
from google import genai
from google.genai import types

print("1. Initializing Gemini client...", flush=True)
client = genai.Client(
    api_key=os.environ["GEMINI_API_KEY"],
    http_options={"timeout": 60.0}
)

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

def get_market_update():
    print("2. Searching market data via Gemini...", flush=True)
    response = client.models.generate_content(
        model="gemini-2.5-flash",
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
    bot_token = os.environ["TELEGRAM_BOT_TOKEN"]
    chat_id = os.environ["TELEGRAM_CHAT_ID"]
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    
    payload = {
        "chat_id": chat_id,
        "text": f"📊 *Daily Market Update*\n\n{text}",
        "parse_mode": "Markdown"
    }
    res = requests.post(url, json=payload, timeout=30)
    res.raise_for_status()

if __name__ == "__main__":
    report = get_market_update()
    send_telegram_message(report)
    print("5. Market update sent successfully.", flush=True)
