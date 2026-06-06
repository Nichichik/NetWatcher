import requests
from config import settings


def send_telegram_message(message: str):
    """Функция для отправки уведомлений в Telegram"""
    url = f"https://api.telegram.org/bot{settings.telegram_token}/sendMessage"
    payload = {
        "chat_id": settings.telegram_chat_id,
        "text": message,
        "parse_mode": "HTML"
    }

    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return True
    except Exception as e:
        print(f"Ошибка при отправке: {e}")
        return False


if __name__ == "__main__":
    print("Проверяю связь с Telegram...")
    test_text = "<b>NetWatcher приветствует тебя!</b>\nПроверка настроек прошла успешно."

    if send_telegram_message(test_text):
        print("Успех! Сообщение улетело в Telegram.")
    else:
        print("Ой! Что-то не так. Проверь данные в .env")