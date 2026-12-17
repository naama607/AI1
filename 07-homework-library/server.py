# MCP Server של ספרייה עירונית.
# שימי לב: אסור להדפיס (print) מכאן – ה-stdout הוא ערוץ התקשורת של הפרוטוקול.

import json

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("city-library")

BOOKS = {
    "הנסיך הקטן": {
        "title": "הנסיך הקטן",
        "copies": 3,
        "available": 2,
        "location": "מדור ילדים, מדף 4",
    },
    "הארי פוטר": {
        "title": "הארי פוטר",
        "copies": 2,
        "available": 0,
        "location": "מדור נוער, מדף 1",
        "back_on": "15 בחודש",
    },
}

POLICIES = {
    "השאלה": "השאלה ל-21 יום, עד 5 ספרים. הארכה אחת של 14 יום, באפליקציה.",
    "איחור": "קנס של 1 ₪ ליום איחור, עד תקרה של 30 ₪.",
}


@mcp.tool()
def lookup_book(title: str) -> str:
    """מחזיר זמינות של ספר בספרייה לפי שם הספר: כמה עותקים, כמה זמינים, ואיפה הוא במדף."""
    key = title.strip()
    data = BOOKS.get(key, {"title": key, "error": "הספר לא במאגר"})
    return json.dumps(data, ensure_ascii=False)


@mcp.tool()
def lookup_loan_policy(topic: str) -> str:
    """מחזיר את מדיניות הספרייה בנושא נתון, למשל «השאלה» או «איחור»."""
    topic = topic.strip()
    policy = POLICIES.get(topic)
    if policy is None:
        for name, text in POLICIES.items():
            if name in topic or topic in name:
                policy, topic = text, name
                break
    return json.dumps(
        {"topic": topic, "policy": policy or "לא נמצאה מדיניות בנושא."},
        ensure_ascii=False,
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")