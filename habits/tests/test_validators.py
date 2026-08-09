import pytest
from django.core.exceptions import ValidationError

from habits.validators import (
    validate_duration,
    validate_linked_habit_is_pleasant,
    validate_periodicity,
    validate_pleasant_habit_has_no_reward_or_linked,
    validate_reward_and_linked_habit,
)


def make_habit(**kwargs):
    defaults = {"is_pleasant": False, "reward": None, "related_habit": None}
    defaults.update(kwargs)
    return type("HabitData", (), defaults)()


def test_reward_and_linked_habit_are_mutually_exclusive():
    with pytest.raises(ValidationError):
        validate_reward_and_linked_habit(
            make_habit(reward="Шоколадка", related_habit="obj")
        )
    validate_reward_and_linked_habit(make_habit(reward="Шоколадка"))
    validate_reward_and_linked_habit(make_habit(related_habit="obj"))


def test_linked_habit_must_be_pleasant():
    with pytest.raises(ValidationError):
        validate_linked_habit_is_pleasant(make_habit(related_habit=make_habit()))
    validate_linked_habit_is_pleasant(
        make_habit(related_habit=make_habit(is_pleasant=True))
    )


def test_pleasant_habit_cannot_have_reward_or_linked_habit():
    with pytest.raises(ValidationError):
        validate_pleasant_habit_has_no_reward_or_linked(
            make_habit(is_pleasant=True, reward="Десерт")
        )
    with pytest.raises(ValidationError):
        validate_pleasant_habit_has_no_reward_or_linked(
            make_habit(is_pleasant=True, related_habit="obj")
        )
    validate_pleasant_habit_has_no_reward_or_linked(make_habit(is_pleasant=True))


@pytest.mark.parametrize("value", [0, 8, 100])
def test_periodicity_must_be_between_1_and_7(value):
    with pytest.raises(ValidationError):
        validate_periodicity(value)


@pytest.mark.parametrize("value", [0, 121, 1000])
def test_duration_must_not_exceed_120_seconds(value):
    with pytest.raises(ValidationError):
        validate_duration(value)
