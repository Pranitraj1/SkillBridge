
from django.contrib import admin
from .models import (
    Project,
    CollaborationRequest,
    Notification,
    DirectMessage,
    ProjectBookmark
)
from .models import ProjectReview


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'user',
        'category',
        'team_size',
        'status',
        'created_at',
    )

    list_filter = ('status', 'category')
    search_fields = ('title', 'description', 'required_skills')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(CollaborationRequest)
class CollaborationRequestAdmin(admin.ModelAdmin):
    list_display = (
        'project',
        'requester',
        'status',
        'created_at',
    )

    list_filter = ('status', 'created_at')
    search_fields = ('project__title', 'requester__username')


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = (
        'recipient',
        'sender',
        'message',
        'is_read',
        'created_at',
    )

    list_filter = ('is_read', 'created_at')
    search_fields = ('recipient__username', 'message')

@admin.register(DirectMessage)
class DirectMessageAdmin(admin.ModelAdmin):

    list_display = (
        'sender',
        'receiver',
        'content',
        'is_read',
        'created_at',
    )

    list_filter = ('is_read', 'created_at')

    search_fields = (
        'sender__username',
        'receiver__username',
        'content',
    )
@admin.register(ProjectBookmark)
class ProjectBookmarkAdmin(admin.ModelAdmin):
    list_display = ('user', 'project', 'created_at')
    search_fields = ('user__username', 'project__title')
    list_filter = ('created_at',)


@admin.register(ProjectReview)
class ProjectReviewAdmin(admin.ModelAdmin):
    list_display = (
        'project',
        'reviewer',
        'reviewee',
        'rating',
        'created_at'
    )

    list_filter = ('rating', 'created_at')

    search_fields = (
        'project__title',
        'reviewer__username',
        'reviewee__username',
        'feedback'
    )