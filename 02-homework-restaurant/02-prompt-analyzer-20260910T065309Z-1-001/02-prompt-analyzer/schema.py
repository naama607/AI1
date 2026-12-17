import json
from typing import Literal, Optional
from pydantic import BaseModel, ValidationError


class IntentResult(BaseModel):
    intent: Literal["order", "hours", "other"]
    in_scope: bool
    answer: str


def parse_output(text: str) -> tuple[dict | None, str]:
    raw = (text or "").strip()

    # טיפול נכון בבלוקי קוד של Markdown (כולל זיהוי שפה כמו json או python)
    if raw.startswith("```"):
        parts = raw.split("\n", 1)
        if len(parts) > 1:
            raw = parts[1]
        if raw.endswith("```"):
            raw = raw[:-3]
        raw = raw.strip()

    # חילוץ תוכן ה-JSON מתוך טקסט עוטף במידת הצורך
    start, end = raw.find("{"), raw.rfind("}")
    if start >= 0 and end > start:
        raw = raw[start: end + 1]

    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return None, "המודל לא החזיר JSON תקין."

    try:
        parsed = IntentResult.model_validate(data)
        return parsed.model_dump(), ""
    except ValidationError as exc:
        field = exc.errors()[0].get("loc", ("?",))[0]
        return None, f"ה-JSON לא עמד בסכימה (שדה {field})."