from celery import shared_task
from django.utils import timezone

from habits.models import Habit
from tg.telegram import send_message


def habit_due_now(habit, now):
    delta_days = (now.date() - habit.created_at.date()).days
    if delta_days < 0 or delta_days % habit.periodicity != 0:
        return False
    return habit.time.strftime("%H:%M") == now.strftime("%H:%M")


@shared_task
def send_habit_reminders():
    now = timezone.localtime()
    habits = Habit.objects.filter(
        is_pleasant=False, owner__telegram_chat_id__isnull=False
    ).select_related("owner")
    sent = 0
    for habit in habits:
        if habit_due_now(habit, now):
            message = (
                f"Напоминание: {habit.action} в {habit.time.strftime('%H:%M')} "
                f"в {habit.place}."
            )
            send_message(habit.owner.telegram_chat_id, message)
            sent += 1
    return f"Отправлено напоминаний: {sent}"
