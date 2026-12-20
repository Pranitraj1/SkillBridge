from django.contrib import admin
from .models import Skill


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'user',
        'category',
        'skill_type',
        'level',
        'is_active',
        'created_at'
    )

    list_filter = (
        'skill_type',
        'level',
        'is_active'
    )

    search_fields = (
        'title',
        'category',
        'description',
        'user__username'
    )