from datetime import timedelta
from unittest import mock

import pytest
from django.utils import timezone

from habits.models import Habit
from tg.tasks import habit_due_now, send_habit_reminders


@pytest.fixture
def now():
    return timezone.localtime().replace(second=0, microsecond=0)


def make_habit(user, now, **kwargs):
    habit = Habit.objects.create(
        owner=user,
        place="Квартира",
        time=now.time(),
        action="Сделать зарядку",
        **kwargs,
    )
    habit.created_at = now
    habit.save(update_fields=["created_at"])
    return habit


@pytest.mark.parametrize(
    ("habit_kwargs", "delta_days", "delta_hours", "expected"),
    [
        ({}, 0, 0, True),
        ({}, 0, 1, False),
        ({"periodicity": 2}, 1, 0, False),
        ({"periodicity": 2}, 2, 0, True),
    ],
)
def test_habit_due_now(user, now, habit_kwargs, delta_days, delta_hours, expected):
    habit = make_habit(user, now, **habit_kwargs)
    moment = now + timedelta(days=delta_days, hours=delta_hours)
    assert habit_due_now(habit, moment) is expected


@mock.patch("tg.tasks.send_message")
def test_send_habit_reminders_sends_for_due_habit(mock_send, user, now):
    user.telegram_chat_id = 123456
    user.save(update_fields=["telegram_chat_id"])
    make_habit(user, now)
    assert send_habit_reminders() == "Отправлено напоминаний: 1"
    mock_send.assert_called_once()
    chat_id, message = mock_send.call_args[0]
    assert chat_id == 123456
    assert "Сделать зарядку" in message


@pytest.mark.parametrize(
    ("variant", "chat_id"),
    [("no_chat", None), ("pleasant", 123456), ("not_due", 123456)],
)
@mock.patch("tg.tasks.send_message")
def test_send_habit_reminders_skips(mock_send, user, now, variant, chat_id):
    user.telegram_chat_id = chat_id
    user.save(update_fields=["telegram_chat_id"])
    habit = make_habit(user, now, is_pleasant=(variant == "pleasant"))
    if variant == "not_due":
        habit.time = (now + timedelta(hours=2)).time()
        habit.save(update_fields=["time"])
    assert send_habit_reminders() == "Отправлено напоминаний: 0"
    mock_send.assert_not_called()
