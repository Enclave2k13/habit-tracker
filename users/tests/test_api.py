import pytest
from django.urls import reverse

from users.models import User

REGISTER_URL = reverse("users:register")
TOKEN_URL = reverse("users:token_obtain_pair")
TOKEN_REFRESH_URL = reverse("users:token_refresh")
PROFILE_URL = reverse("users:profile")


def test_register(api_client):
    response = api_client.post(
        REGISTER_URL,
        {"email": "newuser@example.com", "password": "StrongPass123!"},
        format="json",
    )
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "newuser@example.com"
    assert "password" not in body
    user = User.objects.get(email="newuser@example.com")
    assert user.check_password("StrongPass123!")


@pytest.mark.parametrize(
    "payload",
    [
        {"email": "newuser@example.com", "password": "short"},
        {"password": "StrongPass123!"},
    ],
)
def test_register_invalid(api_client, payload):
    assert api_client.post(REGISTER_URL, payload, format="json").status_code == 400


def test_register_duplicate_email(api_client, user):
    response = api_client.post(
        REGISTER_URL,
        {"email": user.email, "password": "StrongPass123!"},
        format="json",
    )
    assert response.status_code == 400


def test_token_obtain_and_refresh(api_client, user):
    token = api_client.post(
        TOKEN_URL,
        {"email": user.email, "password": "StrongPass123!"},
        format="json",
    )
    assert token.status_code == 200
    assert "access" in token.json()
    assert "refresh" in token.json()
    refreshed = api_client.post(
        TOKEN_REFRESH_URL, {"refresh": token.json()["refresh"]}, format="json"
    )
    assert refreshed.status_code == 200
    assert "access" in refreshed.json()
    wrong = api_client.post(
        TOKEN_URL,
        {"email": user.email, "password": "WrongPass123!"},
        format="json",
    )
    assert wrong.status_code == 401


def test_profile_get_and_update_password(auth_client, user):
    profile = auth_client.get(PROFILE_URL)
    assert profile.status_code == 200
    assert profile.json()["email"] == user.email
    auth_client.patch(PROFILE_URL, {"password": "NewPass123!"}, format="json")
    user.refresh_from_db()
    assert user.check_password("NewPass123!")


def test_profile_requires_auth_and_telegram_read_only(api_client, auth_client, user):
    assert api_client.get(PROFILE_URL).status_code == 401
    auth_client.patch(PROFILE_URL, {"telegram_chat_id": 123456}, format="json")
    user.refresh_from_db()
    assert user.telegram_chat_id is None
