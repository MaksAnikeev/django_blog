from django.contrib.auth.models import AbstractUser
from phonenumber_field.modelfields import PhoneNumberField
from django.db import models


class User(AbstractUser):
    phone_number = PhoneNumberField(
        verbose_name='номер телефона',
        region='RU',
        db_index=True
    )
    telegram_name = models.CharField(
        unique=True,
        null=True,
        blank=True,
        verbose_name='Имя в телеграм'
    )

    class Meta:
        db_table = 'user'
        verbose_name = 'пользователь'
        verbose_name_plural = 'пользователи'

    def __str__(self):
        return self.username


