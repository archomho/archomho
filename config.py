# ===== הגדרות ראשיות =====
import os
from dotenv import load_dotenv
load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")

# Chat IDs של הקבוצות שלך (מספרים שליליים לקבוצות)
# הרץ את get_chat_ids.py כדי לקבל אותם אוטומטית
GROUP_IDS = [
]

# כמה פוסטים ביום לכל קבוצה
POSTS_PER_DAY = 10

# שעות פעילות (כדי לא לשלוח בלילה)
ACTIVE_START_HOUR = 8
ACTIVE_START_MINUTE = 0   # 08:00 (מחר ואילך)
ACTIVE_END_HOUR = 23
ACTIVE_END_MINUTE = 59    # 23:59 (עד חצות)

FIRST_DAY = "2026-05-25"  # היום בלבד — מתחיל מוקדם יותר
FIRST_DAY_START_HOUR = 5
FIRST_DAY_START_MINUTE = 30  # 05:30

POST_INTERVAL_MINUTES = 5  # כל כמה דקות לפרסם לכל קבוצה

# CryptoPanic API (חינמי - הרשם ב- cryptopanic.com)
CRYPTOPANIC_API_KEY = os.getenv("CRYPTOPANIC_API_KEY", "")  # אופציונלי, עובד גם בלי

# מילות מפתח חזקות לSEO
TOP_KEYWORDS = [
    "#Bitcoin", "#BTC", "#Crypto", "#Cryptocurrency",
    "#Web3", "#DeFi", "#Blockchain", "#CryptoNews",
    "#Altcoin", "#ETH", "#Ethereum", "#BullRun",
    "#CryptoMarket", "#HODL", "#ToTheMoon",
    "#ביטקוין", "#קריפטו", "#בלוקצ'יין",
    "#איתותיקריפטו", "#חדשותקריפטו", "#ביטקויןישראל",
    "#השקעות", "#מטבעותדיגיטליים",
]

# כמה מילות מפתח בכל פוסט
KEYWORDS_PER_POST = 10
