import pytest
from rest_framework.test import APIClient

from users.models import User


@pytest.fixture
def user(db):
    return User.objects.create_user(
        email="user@example.com", password="StrongPass123!"
    )


@pytest.fixture
def other_user(db):
    return User.objects.create_user(
        email="other@example.com", password="StrongPass123!"
    )


@pytest.fixture
def api_client(db):
    return APIClient()


@pytest.fixture
def auth_client(user):
    client = APIClient()
    client.force_authenticate(user=user)
    return client


@pytest.fixture
def other_auth_client(other_user):
    client = APIClient()
    client.force_authenticate(user=other_user)
    return client


@pytest.fixture
def habit_payload():
    return {
        "place": "Квартира",
        "time": "10:00:00",
        "action": "Выпить стакан воды",
        "periodicity": 1,
        "execution_time": 60,
    }
