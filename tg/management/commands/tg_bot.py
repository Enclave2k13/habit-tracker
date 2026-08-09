import time

from django.core.management.base import BaseCommand

from tg.telegram import get_updates, send_message
from users.models import User

LINK_SUCCESS_TEXT = "Привязка выполнена. Уведомления будут приходить сюда."
LINK_NEED_EMAIL_TEXT = "Отправьте ваш email, указанный при регистрации."


def process_update(update):
    message = update.get("message") or update.get("edited_message")
    if not message or "text" not in message:
        return
    chat_id = message["chat"]["id"]
    text = message["text"].strip()
    user = User.objects.filter(email__iexact=text).first()
    if user:
        user.telegram_chat_id = chat_id
        user.save(update_fields=["telegram_chat_id"])
        send_message(chat_id, LINK_SUCCESS_TEXT)
    else:
        send_message(chat_id, LINK_NEED_EMAIL_TEXT)


class Command(BaseCommand):
    help = "Запускает бота для привязки telegram chat_id по email пользователя."

    def handle(self, *args, **options):
        self.stdout.write("Бот запущен. Отправьте боту ваш email для привязки.")
        offset = 0
        while True:
            try:
                updates = get_updates(offset=offset)
                for update in updates:
                    offset = update["update_id"] + 1
                    process_update(update)
            except Exception as exc:  # noqa: BLE001
                self.stderr.write(f"Ошибка: {exc}")
            time.sleep(2)
