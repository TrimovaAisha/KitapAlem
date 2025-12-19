import re

def normalize_question(text: str) -> str:
    text = (text or "").strip().lower()
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^\wа-яё0-9\s-]", "", text, flags=re.IGNORECASE)
    return text[:400]
