import pytest
from django.urls import reverse

from habits.models import Habit


@pytest.fixture
def create_habits(user):
    def _create(count):
        return [
            Habit.objects.create(
                owner=user,
                place="Квартира",
                time="10:00:00",
                action=f"Привычка {i}",
            )
            for i in range(count)
        ]

    return _create


def test_list_own_habits_paginated(auth_client, create_habits):
    create_habits(6)
    first = auth_client.get(reverse("habits:habit-list"))
    assert first.status_code == 200
    body = first.json()
    assert body["count"] == 6
    assert len(body["results"]) == 5
    assert body["previous"] is None
    assert "limit=5" in body["next"]
    second = auth_client.get(
        reverse("habits:habit-list"), {"limit": 5, "offset": 5}
    ).json()
    assert second["count"] == 6
    assert len(second["results"]) == 1


def test_list_own_excludes_other_users(auth_client, other_user):
    Habit.objects.create(
        owner=other_user, place="Офис", time="09:00:00", action="Чужая привычка"
    )
    assert auth_client.get(reverse("habits:habit-list")).json()["count"] == 0


def test_create_habit_sets_owner(auth_client, user, habit_payload):
    response = auth_client.post(
        reverse("habits:habit-list"), habit_payload, format="json"
    )
    assert response.status_code == 201
    assert response.json()["owner"] == user.id
    assert Habit.objects.get().owner == user


def test_create_habit_rejects_invalid_payloads(
    auth_client, user, other_user, habit_payload
):
    pleasant = Habit.objects.create(
        owner=user,
        place="Ванная",
        time="10:05:00",
        action="Принять ванну",
        is_pleasant=True,
    )
    regular = Habit.objects.create(
        owner=user, place="Кухня", time="11:00:00", action="Полезная"
    )
    foreign_pleasant = Habit.objects.create(
        owner=other_user,
        place="Офис",
        time="12:00:00",
        action="Чужая приятная",
        is_pleasant=True,
    )
    invalid_payloads = [
        {**habit_payload, "execution_time": 300},
        {**habit_payload, "periodicity": 10},
        {**habit_payload, "reward": "Шоколад", "related_habit": pleasant.id},
        {**habit_payload, "is_pleasant": True, "reward": "Шоколад"},
        {**habit_payload, "is_pleasant": True, "related_habit": pleasant.id},
        {**habit_payload, "related_habit": regular.id},
        {**habit_payload, "related_habit": foreign_pleasant.id},
    ]
    for payload in invalid_payloads:
        response = auth_client.post(
            reverse("habits:habit-list"), payload, format="json"
        )
        assert response.status_code == 400, payload


def test_create_habit_with_linked_pleasant(auth_client, user, habit_payload):
    pleasant = Habit.objects.create(
        owner=user,
        place="Ванная",
        time="10:05:00",
        action="Принять ванну",
        is_pleasant=True,
    )
    response = auth_client.post(
        reverse("habits:habit-list"),
        {**habit_payload, "related_habit": pleasant.id},
        format="json",
    )
    assert response.status_code == 201
    assert response.json()["related_habit"] == pleasant.id


def test_public_list(auth_client, other_user, create_habits):
    create_habits(2)
    public = Habit.objects.create(
        owner=other_user,
        place="Парк",
        time="12:00:00",
        action="Прогулка",
        is_public=True,
    )
    body = auth_client.get(reverse("habits:habit-public-list")).json()
    assert body["count"] == 1
    assert body["results"][0]["id"] == public.id


def test_retrieve_update_delete_own_habit(auth_client, user, habit_payload):
    habit = Habit.objects.create(owner=user, **habit_payload)
    url = reverse("habits:habit-detail", args=[habit.id])
    assert auth_client.get(url).status_code == 200
    updated = auth_client.patch(url, {"action": "Новое действие"}, format="json")
    assert updated.status_code == 200
    assert updated.json()["action"] == "Новое действие"
    assert auth_client.delete(url).status_code == 204
    assert Habit.objects.count() == 0


def test_other_user_cannot_access_habit(other_auth_client, user, habit_payload):
    habit = Habit.objects.create(owner=user, is_public=True, **habit_payload)
    url = reverse("habits:habit-detail", args=[habit.id])
    assert other_auth_client.get(url).status_code == 404
    assert (
        other_auth_client.patch(url, {"action": "Взлом"}, format="json").status_code
        == 404
    )
    assert other_auth_client.delete(url).status_code == 404


def test_unauthenticated_denied(api_client):
    assert api_client.get(reverse("habits:habit-list")).status_code == 401
    assert api_client.get(reverse("habits:habit-public-list")).status_code == 401
