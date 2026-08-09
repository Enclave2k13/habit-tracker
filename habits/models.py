from django.conf import settings
from django.db import models

from habits.validators import (
    validate_duration,
    validate_periodicity,
    validate_pleasant_habit_has_no_reward_or_linked,
    validate_reward_and_linked_habit,
    validate_linked_habit_is_pleasant,
)


class Habit(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="habits",
        verbose_name="Пользователь",
    )
    place = models.CharField(max_length=255, verbose_name="Место")
    time = models.TimeField(verbose_name="Время")
    action = models.CharField(max_length=255, verbose_name="Действие")
    is_pleasant = models.BooleanField(
        default=False, verbose_name="Признак приятной привычки"
    )
    related_habit = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="linked_to",
        verbose_name="Связанная привычка",
    )
    periodicity = models.PositiveSmallIntegerField(
        default=1,
        validators=[validate_periodicity],
        verbose_name="Периодичность (в днях)",
    )
    reward = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        verbose_name="Вознаграждение",
    )
    execution_time = models.PositiveSmallIntegerField(
        default=120,
        validators=[validate_duration],
        verbose_name="Время на выполнение (в секундах)",
    )
    is_public = models.BooleanField(
        default=False, verbose_name="Признак публичности"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Создана")

    class Meta:
        verbose_name = "Привычка"
        verbose_name_plural = "Привычки"
        ordering = ["created_at"]

    def __str__(self):
        return self.action

    def clean(self):
        validate_reward_and_linked_habit(self)
        validate_linked_habit_is_pleasant(self)
        validate_pleasant_habit_has_no_reward_or_linked(self)
