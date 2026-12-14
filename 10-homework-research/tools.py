# קובץ 2 – כלי המחקר
# web_search ו-scrape_url. בדמו אין רשת: התוצאות קבועות (stub), כדי שהכל ירוץ בכיתה.
# בפרויקט 2 מחליפים ב-Tavily / Firecrawl (Firecrawl אם Tavily חסום).
# הכלל החשוב כאן: scrape_url **חותך** את הדף לפני שהמודל רואה אותו.

from langchain.tools import tool

MAX_SCRAPE_CHARS = 400  # בלי חיתוך, דף אחד שווה אלפי טוקנים בהיסטוריה לכל ההמשך (Context Rot)

RESULTS = [
    {"title": "ספריות עירוניות בישראל: סקירה", "url": "https://example.com/israel-libraries",
     "snippet": "מספר הסניפים, שעות פתיחה ומנויים."},
    {"title": "ספרייה דיגיטלית: השאלת ספרים מהבית", "url": "https://example.com/digital-lending",
     "snippet": "איך משאילים ספר אלקטרוני באפליקציה."},
    {"title": "קנסות איחור: מה נהוג", "url": "https://example.com/late-fees",
     "snippet": "השוואה בין ספריות לגבי קנסות וביטולם."},
]

_BODY = (
    "ספרייה עירונית מציעה השאלת ספרים, מנויים ופעילויות לקהילה. "
    "רוב הספריות מאפשרות הארכת השאלה אחת, ויש הבדלים בקנסות האיחור. "
)
PAGES = {r["url"]: f"{r['title']}. " + _BODY * 12 for r in RESULTS}


@tool
def web_search(query: str) -> str:
    """חיפוש מידע עדכני באינטרנט. מחזיר כותרות, כתובות ותקצירים. השתמשי כשצריך עובדה על העולם ואין לך מקור."""
    lines = [f"{i}. {r['title']} — {r['url']} — {r['snippet']}" for i, r in enumerate(RESULTS, 1)]
    return "\n".join(lines)


@tool
def scrape_url(url: str) -> str:
    """שולף את תוכן הדף בכתובת נתונה (אחרי web_search). מחזיר רק את תחילת הדף. השתמשי כשצריך פרטים מדף מסוים."""
    text = PAGES.get(url.strip())
    if text is None:
        return "הדף לא נמצא."
    if len(text) > MAX_SCRAPE_CHARS:
        return f"{text[:MAX_SCRAPE_CHARS]} [נחתך: {MAX_SCRAPE_CHARS} תווים מתוך {len(text)}]"
    return text


TOOLS = [web_search, scrape_url]
