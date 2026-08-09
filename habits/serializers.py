from rest_framework import serializers

from habits.models import Habit
from habits.validators import (
    validate_pleasant_habit_has_no_reward_or_linked,
    validate_reward_and_linked_habit,
    validate_linked_habit_is_pleasant,
)


class HabitSerializer(serializers.ModelSerializer):
    owner = serializers.ReadOnlyField(source="owner.id")

    class Meta:
        model = Habit
        fields = (
            "id",
            "owner",
            "place",
            "time",
            "action",
            "is_pleasant",
            "related_habit",
            "periodicity",
            "reward",
            "execution_time",
            "is_public",
            "created_at",
        )
        read_only_fields = ("id", "owner", "created_at")
        extra_kwargs = {
            "periodicity": {"min_value": 1, "max_value": 7},
            "execution_time": {"min_value": 1, "max_value": 120},
        }

    def _collect(self, attrs):
        instance = type(
            "ValidatorData",
            (),
            {
                "reward": attrs.get("reward", getattr(self.instance, "reward", None)),
                "related_habit": attrs.get(
                    "related_habit", getattr(self.instance, "related_habit", None)
                ),
                "is_pleasant": attrs.get(
                    "is_pleasant", getattr(self.instance, "is_pleasant", False)
                ),
            },
        )
        return instance

    def validate(self, attrs):
        data = self._collect(attrs)
        validate_reward_and_linked_habit(data)
        validate_linked_habit_is_pleasant(data)
        validate_pleasant_habit_has_no_reward_or_linked(data)

        related_habit = attrs.get("related_habit")
        if related_habit is not None:
            if related_habit.owner_id != self.context["request"].user.id:
                raise serializers.ValidationError(
                    "Связанная привычка должна принадлежать текущему пользователю."
                )
        return attrs

    def create(self, validated_data):
        validated_data["owner"] = self.context["request"].user
        return super().create(validated_data)
