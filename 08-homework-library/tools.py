# המידע והפעולות של ספרייה עירונית.
# המודל לעולם לא נכנס לכאן. ב-Agent הוא מבקש ואנחנו מריצות.
# ב-Workflow אפילו הוא לא מבקש: הקוד קורא לפונקציות בעצמו.

import json
import re

# מנויים וקנסות. (בדמו: חשבונות וחיובים)
ACCOUNTS = {
    "205": {
        "member": "205",
        "amount": "12 ₪",
        "note": "קנס איחור של 12 ₪ על הספר «הנסיך הקטן», 12 ימי איחור.",
        "refund_eligible": True,
    },
    "300": {
        "member": "300",
        "amount": "0 ₪",
        "note": "אין קנסות פתוחים.",
        "refund_eligible": False,
    },
}

# בקשות השאלה. (בדמו: הזמנות)
ORDERS = {
    "41": {
        "order": "41",
        "status": "ממתין לאיסוף",
        "eta": "עד יום חמישי",
        "note": "בקשה 41: הספר «הארי פוטר» ממתין לאיסוף בדלפק עד יום חמישי.",
    },
    "52": {
        "order": "52",
        "status": "בתור",
        "eta": "בעוד כשבוע",
        "note": "בקשה 52: הספר «הארי פוטר» בתור, צפוי בעוד כשבוע.",
    },
}

POLICIES = {
    "איחור": "קנס של 1 ₪ ליום איחור, עד תקרה של 30 ₪. ביטול קנס רק אחרי אימות מול הדלפק.",
    "השאלה": "השאלה ל-21 יום, עד 5 ספרים. הארכה אחת של 14 יום, באפליקציה.",
}

_ACCOUNT_RE = re.compile(r"(?:לקוח|מנוי|חבר)\s*(?:מספר\s*)?(\d+)")
_ORDER_RE = re.compile(r"(?:הזמנה|השאלה|בקשה)\s*(?:מספר\s*)?(\d+)")


def extract_account_id(text: str) -> str | None:
    m = _ACCOUNT_RE.search(text or "")
    return m.group(1) if m else None


def extract_order_id(text: str) -> str | None:
    m = _ORDER_RE.search(text or "")
    return m.group(1) if m else None


def guess_policy_topic(text: str) -> str | None:
    """כלל פשוט של הקוד (לא של המודל): איזה נושא מדיניות מתאים להודעה."""
    if any(w in text for w in ("איחור", "קנס")):
        return "איחור"
    if any(w in text for w in ("הארכה", "להאריך", "השאלה")):
        return "השאלה"
    return None


def lookup_account(account_id: str) -> str:
    key = account_id.strip()
    data = ACCOUNTS.get(key, {"member": key, "error": "המנוי לא במאגר"})
    return json.dumps(data, ensure_ascii=False)


def lookup_order(order_id: str) -> str:
    key = order_id.strip()
    data = ORDERS.get(key, {"order": key, "error": "הבקשה לא במאגר"})
    return json.dumps(data, ensure_ascii=False)


def lookup_policy(topic: str) -> str:
    topic = topic.strip()
    policy = POLICIES.get(topic)
    if policy is None:
        for name, text in POLICIES.items():
            if name in topic or topic in name:
                policy, topic = text, name
                break
    if policy is None:
        return json.dumps({"topic": topic, "error": "לא נמצאה מדיניות בנושא."}, ensure_ascii=False)
    return json.dumps({"topic": topic, "policy": policy}, ensure_ascii=False)


def run_action(name: str, action_input: str) -> str:
    if name == "lookup_account":
        return lookup_account(action_input)
    if name == "lookup_policy":
        return lookup_policy(action_input)
    if name == "lookup_order":
        return lookup_order(action_input)
    return json.dumps({"error": f"פעולה לא מוכרת: {name}"}, ensure_ascii=False)