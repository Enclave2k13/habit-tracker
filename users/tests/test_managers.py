import pytest

from users.models import User


def test_create_superuser(db):
    user = User.objects.create_superuser(
        email="admin@example.com", password="AdminPass123!"
    )
    assert user.is_staff is True
    assert user.is_superuser is True
    assert user.check_password("AdminPass123!")


@pytest.mark.parametrize(
    "extra", [{"is_staff": False}, {"is_superuser": False}]
)
def test_create_superuser_requires_flags(db, extra):
    with pytest.raises(ValueError):
        User.objects.create_superuser(
            email="admin@example.com", password="AdminPass123!", **extra
        )


def test_create_user_validation(db):
    with pytest.raises(ValueError):
        User.objects.create_user(email="", password="StrongPass123!")
    user = User.objects.create_user(
        email="UPPER@Example.com", password="StrongPass123!"
    )
    assert user.email == "UPPER@example.com"
