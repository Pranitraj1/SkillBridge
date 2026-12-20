
from django.urls import path
from . import views

urlpatterns = [
    path('', views.project_list, name='project_list'),

    path('create/', views.create_project, name='create_project'),

    path('<int:project_id>/', views.project_detail, name='project_detail'),

    path('<int:project_id>/edit/', views.edit_project, name='edit_project'),

    path('<int:project_id>/delete/', views.delete_project, name='delete_project'),

    path('<int:project_id>/request/', views.request_to_join, name='request_to_join'),

    path('my-requests/', views.received_requests, name='received_requests'),

    path(
        'requests/<int:request_id>/<str:status>/',
        views.update_request_status,
        name='update_request_status'
    ),

    path('dashboard/', views.student_dashboard, name='student_dashboard'),

    path('notifications/', views.notification_list, name='notification_list'),

    path(
        'notifications/<int:notification_id>/read/',
        views.mark_notification_read,
        name='mark_notification_read'
    ),

    path('discover/', views.discover_projects, name='discover_projects'),

    path('messages/', views.message_inbox, name='message_inbox'),

    path('messages/<int:user_id>/', views.direct_message, name='direct_message'),

    path('saved/', views.saved_projects, name='saved_projects'),

    path('bookmark/<int:project_id>/', views.toggle_project_bookmark, name='toggle_project_bookmark'),

    path(
        'review/<int:project_id>/<int:user_id>/',
        views.submit_project_review,
        name='submit_project_review'
    ),

    path('my-reviews/', views.received_reviews, name='received_reviews'),

    path('smart-matches/', views.smart_matches, name='smart_matches'),

    # Feature 15 - Admin Analytics Dashboard
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
]
