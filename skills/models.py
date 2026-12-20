from django.db import models
from django.contrib.auth.models import User


class Skill(models.Model):

    SKILL_TYPE_CHOICES = [
        ('OFFER', 'Offering a Skill'),
        ('REQUEST', 'Looking for a Skill'),
    ]

    LEVEL_CHOICES = [
        ('BEGINNER', 'Beginner'),
        ('INTERMEDIATE', 'Intermediate'),
        ('ADVANCED', 'Advanced'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='skills'
    )

    title = models.CharField(max_length=100)

    category = models.CharField(max_length=100)

    description = models.TextField()

    skill_type = models.CharField(
        max_length=10,
        choices=SKILL_TYPE_CHOICES
    )

    level = models.CharField(
        max_length=15,
        choices=LEVEL_CHOICES,
        default='BEGINNER'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['-created_at']

