from django.db import models
from django.contrib.auth.models import User


class Profile(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    full_name = models.CharField(max_length=100)

    college = models.CharField(max_length=150)

    department = models.CharField(max_length=100)

    year = models.CharField(max_length=30)

    profile_picture = models.ImageField(
        upload_to='profile_pictures/',
        blank=True,
        null=True
    )

    bio = models.TextField(blank=True)

    skills = models.CharField(
        max_length=500,
        blank=True
    )

    linkedin = models.URLField(blank=True)

    github = models.URLField(blank=True)

    def __str__(self):
        return self.user.username
