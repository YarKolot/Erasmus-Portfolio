from django.db import models
from django.contrib.auth.hashers import make_password, check_password


class User(models.Model):

    username = models.CharField(max_length=150, unique=True)
    password = models.CharField(max_length=128, help_text='Password hash')

    def set_password(self, raw_password: str):
        self.password = make_password(raw_password)

    def check_password(self, raw_password: str) -> bool:
        return check_password(raw_password, self.password)

    def __str__(self):
        return self.username
