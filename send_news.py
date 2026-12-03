import os
import xml.etree.ElementTree as ET
import requests

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
RSS_URL = "https://feeds.finance.yahoo.com/rss/2.0/headline?s=SPY,NVDA,KO,WMT,GC=F&region=US&lang=en-US"


def send_telegram(text: str) -> None:
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": text,
        "disable_web_page_preview": True,
    }
    resp = requests.post(url, json=payload, timeout=20)
    resp.raise_for_status()


def main() -> None:
    if not BOT_TOKEN or not CHAT_ID:
        raise ValueError("Missing TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID environment variables.")

    resp = requests.get(RSS_URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=20)
    resp.raise_for_status()

    root = ET.fromstring(resp.content)
    items = root.findall("./channel/item")

    if not items:
        send_telegram("🌅 Morning Market News\n\nไม่พบรายการข่าวในขณะนี้")
        return

    lines = ["🌅 Morning Market News", ""]
    for idx, item in enumerate(items[:5], start=1):
        title = (item.findtext("title") or "(ไม่มีหัวข้อข่าว)").strip()
        link = (item.findtext("link") or "").strip()
        lines.append(f"{idx}. {title}")
        if link:
            lines.append(link)
        lines.append("")

    message = "\n".join(lines).strip()
    send_telegram(message)


if __name__ == "__main__":
    main()
