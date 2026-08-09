from django.contrib.auth.models import AbstractUser
from django.db import models

from users.managers import UserManager


class User(AbstractUser):
    username = None
    email = models.EmailField(unique=True, verbose_name="Email")
    telegram_chat_id = models.BigIntegerField(
        null=True,
        blank=True,
        verbose_name="Telegram chat ID",
        help_text="Идентификатор чата пользователя в Telegram",
    )

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    def __str__(self):
        return self.email
