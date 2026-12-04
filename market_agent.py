import os
import requests
from google import genai
from google.genai import types

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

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
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=PROMPT,
        config=types.GenerateContentConfig(
            tools=[{"google_search": {}}],
            temperature=0.0,
        ),
    )
    return response.text

def send_telegram_message(text):
    bot_token = os.environ["TELEGRAM_BOT_TOKEN"]
    chat_id = os.environ["TELEGRAM_CHAT_ID"]
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"

    payload = {
        "chat_id": chat_id,
        "text": f"📊 *Daily Market Update*\n\n{text}",
        "parse_mode": "Markdown"
    }
    res = requests.post(url, json=payload)
    res.raise_for_status()

if __name__ == "__main__":
    report = get_market_update()
    send_telegram_message(report)
    print("Market update sent successfully.")
