import pytest
from django.core.exceptions import ValidationError

from habits.models import Habit


def test_habit_defaults(user):
    habit = Habit.objects.create(
        owner=user, place="Квартира", time="08:00:00", action="Пить воду"
    )
    assert habit.periodicity == 1
    assert habit.execution_time == 120
    assert habit.is_pleasant is False
    assert habit.is_public is False
    assert habit.related_habit is None
    assert str(habit) == "Пить воду"
    assert user.habits.count() == 1


def test_habit_linked_pleasant_habit(user):
    pleasant = Habit.objects.create(
        owner=user,
        place="Ванная",
        time="08:05:00",
        action="Принять ванну",
        is_pleasant=True,
    )
    habit = Habit.objects.create(
        owner=user,
        place="Квартира",
        time="08:00:00",
        action="Сделать зарядку",
        related_habit=pleasant,
    )
    assert habit.related_habit == pleasant
    assert list(pleasant.linked_to.all()) == [habit]


def test_habit_clean_rejects_reward_and_linked_habit(user):
    pleasant = Habit.objects.create(
        owner=user,
        place="Ванная",
        time="08:05:00",
        action="Принять ванну",
        is_pleasant=True,
    )
    habit = Habit(
        owner=user,
        place="Квартира",
        time="08:00:00",
        action="Сделать зарядку",
        reward="Шоколад",
        related_habit=pleasant,
    )
    with pytest.raises(ValidationError):
        habit.clean()


def test_habit_clean_rejects_pleasant_with_reward(user):
    habit = Habit(
        owner=user,
        place="Квартира",
        time="08:00:00",
        action="Приятная привычка",
        is_pleasant=True,
        reward="Шоколад",
    )
    with pytest.raises(ValidationError):
        habit.clean()


def test_habit_clean_ok(user):
    habit = Habit(
        owner=user,
        place="Квартира",
        time="08:00:00",
        action="Сделать зарядку",
        reward="Шоколад",
    )
    habit.clean()
