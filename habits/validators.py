from django.core.exceptions import ValidationError

MIN_PERIODICITY = 1
MAX_PERIODICITY = 7
MAX_DURATION = 120


def validate_reward_and_linked_habit(instance):
    if instance.reward and instance.related_habit:
        raise ValidationError(
            "Нельзя одновременно указать вознаграждение и связанную привычку."
        )


def validate_linked_habit_is_pleasant(instance):
    if instance.related_habit and not instance.related_habit.is_pleasant:
        raise ValidationError(
            "В связанные привычки могут попадать только привычки с признаком приятной привычки."
        )


def validate_pleasant_habit_has_no_reward_or_linked(instance):
    if instance.is_pleasant and (instance.reward or instance.related_habit):
        raise ValidationError(
            "У приятной привычки не может быть вознаграждения или связанной привычки."
        )


def validate_periodicity(value):
    if value < MIN_PERIODICITY or value > MAX_PERIODICITY:
        raise ValidationError(
            f"Периодичность должна быть не реже 1 раза в {MAX_PERIODICITY} дней."
        )


def validate_duration(value):
    if value <= 0 or value > MAX_DURATION:
        raise ValidationError(
            f"Время на выполнение должно быть не больше {MAX_DURATION} секунд."
        )
