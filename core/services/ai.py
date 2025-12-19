import os
from openai import OpenAI
from openai import RateLimitError, APITimeoutError, APIError

SYSTEM_PROMPT = """
Ты — ассистент сайта KitapAlem.
KitapAlem — платформа обмена книгами внутри Казахстана (только Казахстан).
Пользователи могут: добавлять объявления книг, обмениваться, писать в чате, создавать сообщества.
Отвечай кратко, дружелюбно и по делу.
Если вопрос не относится к обмену книгами/сообществам/работе сайта — уточни, что именно нужно.
"""

def ask_openai(user_text: str) -> str:
    client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

    try:
        resp = client.responses.create(
            model="gpt-4.1-mini",
            input=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_text},
            ],
            temperature=0.4,
        )
        return resp.output_text

    except RateLimitError:
        return ("Сейчас я перегружен и временно не могу ответить через ИИ. "
                "Попробуй задать вопрос чуть позже или сформулируй иначе. "
                "Если вопрос типовой — я отвечу из базы сразу.")

    except (APITimeoutError, APIError):
        return ("Не получилось получить ответ от ИИ из-за временной ошибки сервиса. "
                "Попробуй ещё раз позже.")
