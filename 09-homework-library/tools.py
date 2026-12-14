# הכלים של ספרייה עירונית.
# כל כלי = פונקציה רגילה + @tool. השם והתיאור (docstring) הם מה שהמודל קורא.
# המודל לעולם לא נכנס לכאן. ה-Harness מריץ.

import ast
import json
import operator
import re

from langchain.tools import tool

ACCOUNTS = {
    "205": {
        "customer": "205",
        "note": "קנס איחור של 12 ₪ על הספר «הנסיך הקטן», 12 ימי איחור.",
    },
    "300": {
        "customer": "300",
        "note": "אין קנסות פתוחים.",
    },
}

ORDERS = {
    "41": {"order": "41", "note": "בקשה 41: הספר «הארי פוטר» ממתין לאיסוף בדלפק עד יום חמישי."},
    "52": {"order": "52", "note": "בקשה 52: הספר «הארי פוטר» בתור, צפוי בעוד כשבוע."},
}

KNOWLEDGE = [
    {"id": "late-fee", "text": "איחור: קנס של 1 ₪ ליום איחור, עד תקרה של 30 ₪. ביטול קנס רק אחרי אימות מול הדלפק."},
    {"id": "loan", "text": "השאלה: 21 יום, עד 5 ספרים. הארכה אחת של 14 יום, באפליקציה."},
    {"id": "card", "text": "כרטיס מנוי: הנפקה בדלפק עם תעודה מזהה. כרטיס אבוד מוחלף תמורת 10 ₪."},
]


@tool
def get_account(customer_id: str) -> str:
    """מחזיר את הקנסות ופרטי המנוי לפי מספר מנוי. השתמשי כשהמנוי שואל על קנס או חשבון ויש מספר מנוי."""
    key = customer_id.strip()
    data = ACCOUNTS.get(key, {"customer": key, "note": "המנוי לא במאגר."})
    return json.dumps(data, ensure_ascii=False)


@tool
def search_sources(query: str) -> str:
    """חיפוש במאגר הידע של הספרייה: איחורים, השאלות וכרטיסים. השתמשי כשצריך לדעת מה הנוהל. לא למידע על מנוי מסוים."""

    def words_of(text: str) -> set:
        return {w for w in re.findall(r"\w+", text) if len(w) > 2}

    words = words_of(query)
    scored = [(len(words & words_of(item["text"])), item) for item in KNOWLEDGE]
    scored.sort(key=lambda pair: pair[0], reverse=True)
    best = [item for score, item in scored[:2] if score > 0]
    if not best:
        return "לא נמצא במאגר."
    return " ".join(f"[{item['id']}] {item['text']}" for item in best)


@tool
def lookup_order(order_id: str) -> str:
    """מחזיר מצב בקשת השאלה לפי מספר בקשה. השתמשי כשהמנוי שואל איפה הספר שביקש."""
    key = order_id.strip()
    if key == "13":
        # כשל מכוון: השירות "נופל". ה-Harness צריך להפוך את זה ל-Observation, לא לקריסה.
        raise TimeoutError("שירות הבקשות לא ענה בזמן")
    data = ORDERS.get(key, {"order": key, "note": "הבקשה לא במאגר."})
    return json.dumps(data, ensure_ascii=False)


@tool
def web_search(query: str) -> str:
    """חיפוש באינטרנט למידע עדכני שאינו במאגר הספרייה (חדשות, מזג אוויר). לא לשאלות על קנסות או בקשות."""
    # stub: בדמו אין רשת. בשיעור 10 מחליפים ב-Tavily / Firecrawl.
    return f"[stub] אין חיבור לרשת בדמו. כאן היו מופיעות תוצאות חיפוש עבור: {query}"


_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}


def _eval(node):
    if isinstance(node, ast.Expression):
        return _eval(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval(node.left), _eval(node.right))
    raise ValueError("ביטוי לא נתמך")


@tool
def calculator(expression: str) -> str:
    """מחשבון לחשבון פשוט (+ - * /), למשל «5*1». השתמשי לכל חישוב מספרי, אל תחשבי בראש."""
    value = _eval(ast.parse(expression, mode="eval"))
    return json.dumps({"result": round(value, 2)}, ensure_ascii=False)


TOOLS = [get_account, search_sources, lookup_order, web_search, calculator]