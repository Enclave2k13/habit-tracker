import logging

import requests

logger = logging.getLogger(__name__)

TELEGRAM_API_URL = "https://api.telegram.org/bot{token}"


def send_message(chat_id, text, bot_token=None):
    from django.conf import settings

    token = bot_token or settings.TELEGRAM_BOT_TOKEN
    url = f"{TELEGRAM_API_URL.format(token=token)}/sendMessage"
    response = requests.post(url, data={"chat_id": chat_id, "text": text}, timeout=10)
    response.raise_for_status()
    return response.json()


def get_updates(bot_token=None, offset=None, timeout=20):
    from django.conf import settings

    token = bot_token or settings.TELEGRAM_BOT_TOKEN
    url = f"{TELEGRAM_API_URL.format(token=token)}/getUpdates"
    params = {"timeout": timeout}
    if offset is not None:
        params["offset"] = offset
    response = requests.get(url, params=params, timeout=timeout + 10)
    response.raise_for_status()
    return response.json().get("result", [])
