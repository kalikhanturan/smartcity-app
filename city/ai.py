"""Тұрғын өтінішін Gemini арқылы санаттау. Тестте CITY_PROVIDER арқылы ауыстырылады."""
import json
import os
import time

from django.conf import settings

from .models import CATEGORIES, URGENCY

MIN_LEN = 15
MAX_LEN = 1500


class AIError(Exception):
    """Пайдаланушыға көрсетуге болатын түсінікті қате."""


SCHEMA = {
    "type": "object",
    "properties": {
        "category": {"type": "string", "enum": list(CATEGORIES)},
        "urgency": {"type": "string", "enum": list(URGENCY)},
        "service": {"type": "string"},
        "summary": {"type": "string"},
        "next_step": {"type": "string"},
    },
    "required": ["category", "urgency", "service", "summary", "next_step"],
}

SYSTEM = (
    "Сен қала әкімшілігінің көмекшісісің. Тұрғынның өтінішін оқып, оны санатқа бөл, "
    "жеделдігін бағала (адамның қауіпсіздігіне қатысты болса — high), жауапты қызметті ата, "
    "бір сөйлемдік қысқаша мазмұн мен тұрғынға келесі нақты әрекетті жаз. Жауап қазақ тілінде, "
    "өтініште жоқ фактіні ойлап таппа. next_step — тұрғынға ҰСЫНЫЛАТЫН әрекет (қайда хабарласу, не істеу); "
    "бағдарлама өтінішті ешқайда автоматты жібермейді, сондықтан «жіберілді/жолданды» деп жазба."
)


def _gemini(text: str) -> dict:
    from google import genai
    from google.genai import types

    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise AIError("GEMINI_API_KEY бапталмаған (.env.example қара).")
    client = genai.Client(api_key=key, http_options={"timeout": 40000})
    cfg = types.GenerateContentConfig(system_instruction=SYSTEM, response_mime_type="application/json",
                                      response_schema=SCHEMA, temperature=0.2)
    last = None
    for model in (os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite"), "gemini-3.1-flash-lite"):
        for attempt in range(3):
            try:
                r = client.models.generate_content(model=model, contents=f"ТҰРҒЫН ӨТІНІШІ:\n{text}", config=cfg)
                return json.loads(r.text)
            except Exception as exc:  # желі, квота, жарамсыз JSON
                last = exc
                if any(c in str(exc) for c in ("503", "429", "504")):
                    time.sleep(2 * (attempt + 1))
                    continue
                break
    raise AIError("ЖИ қызметі қазір жауап бермеді. Өтініш сақталмады, кейінірек қайталаңыз.")


def validate(data) -> dict:
    if not isinstance(data, dict):
        raise AIError("ЖИ жауабы дұрыс емес пішімде.")
    if data.get("category") not in CATEGORIES:
        raise AIError("ЖИ белгісіз санат қайтарды.")
    if data.get("urgency") not in URGENCY:
        raise AIError("ЖИ белгісіз жеделдік қайтарды.")
    for k in ("service", "summary", "next_step"):
        if not isinstance(data.get(k), str) or not data[k].strip():
            raise AIError(f"ЖИ жауабында «{k}» бос.")
    return {k: data[k].strip() for k in ("service", "summary", "next_step")} | {
        "category": data["category"], "urgency": data["urgency"]}


def classify(text: str) -> dict:
    text = (text or "").strip()
    if len(text) < MIN_LEN:
        raise AIError(f"Өтініш тым қысқа: кемінде {MIN_LEN} таңба жазыңыз.")
    if len(text) > MAX_LEN:
        raise AIError(f"Өтініш тым ұзын: {MAX_LEN} таңбаға дейін.")
    provider = getattr(settings, "CITY_PROVIDER", None) or _gemini
    return validate(provider(text))
