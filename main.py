import requests
from bs4 import BeautifulSoup
import time
import os

BOT_TOKEN = "7367848998:AAFnwiD9GZgBTtn1IGTSL2Ip57TWorn2DS8"
CHAT_ID = "1326724929"
FORUM_URL = "https://forum.gsmhosting.com/vbb/"
CHECK_INTERVAL = 300  # كل 5 دقائق

SENT_LINKS_FILE = "sent_links.txt"

def send_message(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    params = {"chat_id": CHAT_ID, "text": text}
    try:
        r = requests.get(url, params=params, timeout=10)
        print(f"📤 إرسال رسالة: {r.status_code}")
    except Exception as e:
        print(f"خطأ في إرسال الرسالة: {e}")

def load_sent_links():
    if os.path.exists(SENT_LINKS_FILE):
        with open(SENT_LINKS_FILE, "r", encoding="utf-8") as f:
            return set(line.strip() for line in f)
    return set()

def save_sent_link(link):
    with open(SENT_LINKS_FILE, "a", encoding="utf-8") as f:
        f.write(link + "\n")

def check_forum():
    send_message("🚀 البوت بدأ الفحص الآن")
    try:
        resp = requests.get(FORUM_URL, timeout=10)
        print(f"📡 حالة الاتصال: {resp.status_code}")
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        threads = soup.find_all("a", class_="thread_title")
        sent_links = load_sent_links()

        print("\n🔍 المواضيع التي تم العثور عليها:")
        new_found = False
        for thread in threads:
            title = thread.get_text(strip=True)
            link = thread.get("href")
            if not link.startswith("http"):
                link = "https://forum.gsmhosting.com/vbb/" + link.lstrip("/")

            print(f"- {title} → {link}")

            if link not in sent_links:
                send_message(f"🆕 موضوع جديد: {title}\n{link}")
                save_sent_link(link)
                new_found = True

        if not new_found:
            send_message("ℹ️ لا يوجد مواضيع جديدة حالياً، لكن البوت شغال ✅")

    except Exception as e:
        send_message(f"❌ خطأ أثناء جلب المنتدى: {e}")
        print(f"❌ خطأ: {e}")

while True:
    check_forum()
    time.sleep(CHECK_INTERVAL)
