import os
import sys
import traceback
import requests
import yfinance as yf

def write_summary(message):
    summary_file = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_file:
        with open(summary_file, "a", encoding="utf-8") as f:
            f.write(message + "\n")

def get_yahoo_index(ticker):
    data = yf.Ticker(ticker).history(period="2d")
    if len(data) < 2:
        latest = data.iloc[-1]
        prev_close = latest["Open"]
    else:
        latest = data.iloc[-1]
        prev_close = data.iloc[-2]["Close"]

    current = float(latest["Close"])
    high = float(latest["High"])
    low = float(latest["Low"])
    pct_change = ((current - prev_close) / prev_close) * 100
    direction = "Positive" if pct_change >= 0 else "Negative"
    return (
        f"• Current: {current:,.2f}\n"
        f"• Highest: {high:,.2f}\n"
        f"• Lowest: {low:,.2f}\n"
        f"• Change (%): {direction} by {pct_change:+.2f}%"
    )

def get_nse_breadth():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "application/json",
    }
    session = requests.Session()
    session.get("https://www.nseindia.com", headers=headers, timeout=15)
    res = session.get("https://www.nseindia.com/api/market-data-pre-open?key=ALL", headers=headers, timeout=15)
    if res.ok:
        data = res.json()
        adv = data.get("advances", "N/A")
        dec = data.get("declines", "N/A")
        ratio = round(adv / dec, 2) if isinstance(adv, int) and isinstance(dec, int) and dec > 0 else "N/A"
        return f"• Advances: {adv}\n• Declines: {dec}\n• Advance/Decline Ratio: {ratio}"
    return "• Advances: N/A (Market closed)\n• Declines: N/A\n• Advance/Decline Ratio: N/A"

def build_report():
    dow = get_yahoo_index("^DJI")
    nasdaq = get_yahoo_index("^IXIC")
    vix = get_yahoo_index("^INDIAVIX")
    nse = get_nse_breadth()
    # Nifty 50 futures/index proxy (^NSEI)
    nifty = get_yahoo_index("^NSEI")

    return (
        f"*Dow Jones*\n{dow}\n\n"
        f"*NASDAQ*\n{nasdaq}\n\n"
        f"*India VIX*\n{vix}\n\n"
        f"*NSE India*\n{nse}\n\n"
        f"*Nifty / GIFT Nifty Proxy*\n{nifty}"
    )

def send_telegram_message(text):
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

if __name__ == "__main__":
    try:
        report = build_report()
        send_telegram_message(report)
        write_summary("### ✅ Market update sent successfully!")
    except Exception:
        err = traceback.format_exc()
        print(err, file=sys.stderr, flush=True)
        write_summary(f"### ❌ Script Error\n```text\n{err}\n```")
        sys.exit(1)
