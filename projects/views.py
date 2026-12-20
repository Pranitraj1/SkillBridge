from .forms import ProjectForm, CollaborationRequestForm
from .models import (
    Project,
    CollaborationRequest,
    Notification,
    DirectMessage,
    ProjectBookmark,
    ProjectReview
)
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Avg
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q
from .review_forms import ProjectReviewForm
import re
from skills.models import Skill

from .models import Project
from .forms import ProjectForm


def project_list(request):

    projects = Project.objects.select_related('user').all()

    search_query = request.GET.get('search')
    category = request.GET.get('category')

    if search_query:
        projects = projects.filter(
            title__icontains=search_query
        )

    if category:
        projects = projects.filter(
            category__icontains=category
        )

    return render(request, 'projects/project_list.html', {
        'projects': projects,
        'search_query': search_query,
        'selected_category': category,
    })


@login_required
def create_project(request):

    if request.method == 'POST':

        form = ProjectForm(request.POST)

        if form.is_valid():

            project = form.save(commit=False)
            project.user = request.user
            project.save()

            return redirect('project_list')

    else:
        form = ProjectForm()

    return render(request, 'projects/create_project.html', {
        'form': form
    })




@login_required
def project_detail(request, project_id):
    project = get_object_or_404(
        Project.objects.select_related('user').prefetch_related('members'),
        id=project_id
    )

    has_requested = CollaborationRequest.objects.filter(
        project=project,
        requester=request.user
    ).exists()

    team_members = project.members.all()

    current_team_size = team_members.count() + 1

    available_slots = max(
        0,
        project.team_size - current_team_size
    )

    is_bookmarked = ProjectBookmark.objects.filter(
        user=request.user,
        project=project
    ).exists()

    context = {
        'project': project,
        'has_requested': has_requested,
        'team_members': team_members,
        'current_team_size': current_team_size,
        'available_slots': available_slots,
        'is_bookmarked': is_bookmarked,
    }

    return render(
        request,
        'projects/project_detail.html',
        context
    )

@login_required
def edit_project(request, project_id):

    project = get_object_or_404(
        Project,
        id=project_id,
        user=request.user
    )

    if request.method == 'POST':

        form = ProjectForm(request.POST, instance=project)

        if form.is_valid():
            form.save()
            return redirect('project_detail', project_id=project.id)

    else:
        form = ProjectForm(instance=project)

    return render(request, 'projects/edit_project.html', {
        'form': form,
        'project': project
    })


@login_required
def delete_project(request, project_id):

    project = get_object_or_404(
        Project,
        id=project_id,
        user=request.user
    )

    if request.method == 'POST':
        project.delete()

    return redirect('project_list')


@login_required
def request_to_join(request, project_id):

    project = get_object_or_404(Project, id=project_id)

    if project.user == request.user:
        return redirect('project_detail', project_id=project.id)

    existing_request = CollaborationRequest.objects.filter(
        project=project,
        requester=request.user
    ).exists()

    if existing_request:
        return redirect('project_detail', project_id=project.id)

    if request.method == 'POST':

        form = CollaborationRequestForm(request.POST)

        if form.is_valid():

            collaboration_request = form.save(commit=False)

            collaboration_request.project = project
            collaboration_request.requester = request.user

            collaboration_request.save()

            # Create notification for project owner
            Notification.objects.create(
                recipient=project.user,
                sender=request.user,
                project=project,
                message=(
                    request.user.username +
                    " requested to join your project: " +
                    project.title
                )
            )

            return redirect('project_detail', project_id=project.id)

    else:
        form = CollaborationRequestForm()

    return render(request, 'projects/request_to_join.html', {
        'form': form,
        'project': project
    })


@login_required
def received_requests(request):

    collaboration_requests = CollaborationRequest.objects.filter(
        project__user=request.user
    ).select_related('project', 'requester')

    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>My Collaboration Requests</title>
        <style>
            body {
                font-family: Arial;
                background: #f1f5f9;
                padding: 30px;
            }
            .card {
                background: white;
                padding: 20px;
                margin: 15px 0;
                border-radius: 10px;
            }
            button {
                padding: 10px 18px;
                border: none;
                border-radius: 5px;
                cursor: pointer;
            }
            .accept { background: green; color: white; }
            .reject { background: red; color: white; }
        </style>
    </head>
    <body>
        <h1>My Collaboration Requests</h1>
    """

    for item in collaboration_requests:

        html += f"""
        <div class="card">
            <h2>{item.project.title}</h2>
            <p><b>Student:</b> {item.requester.username}</p>
            <p><b>Message:</b> {item.message}</p>
            <p><b>Status:</b> {item.get_status_display()}</p>
        """

        if item.status == 'PENDING':
            html += f"""
            <form method="POST" action="/projects/requests/{item.id}/ACCEPTED/">
                <input type="hidden" name="csrfmiddlewaretoken" value="{request.META.get('CSRF_COOKIE', '')}">
                <button class="accept">Accept</button>
            </form>
            <form method="POST" action="/projects/requests/{item.id}/REJECTED/">
                <button class="reject">Reject</button>
            </form>
            """

        html += "</div>"

    if not collaboration_requests:
        html += "<h3>No collaboration requests yet.</h3>"

    html += "</body></html>"

    from django.http import HttpResponse
    return HttpResponse(html)



@login_required
def update_request_status(request, request_id, status):

    collaboration_request = get_object_or_404(
        CollaborationRequest,
        id=request_id,
        project__user=request.user
    )

    project = collaboration_request.project

    if request.method == 'POST' and status in ['ACCEPTED', 'REJECTED']:

        if collaboration_request.status == 'PENDING':

            if status == 'ACCEPTED':

                current_team_size = project.members.count() + 1

                if current_team_size >= project.team_size:
                    return redirect('received_requests')

                project.members.add(collaboration_request.requester)

            collaboration_request.status = status
            collaboration_request.save()

            # Notify the student who sent the request
            Notification.objects.create(
                recipient=collaboration_request.requester,
                sender=request.user,
                project=project,
                message=(
                    "Your collaboration request for '"
                    + project.title
                    + "' has been "
                    + status.lower()
                    + "."
                )
            )

    return redirect('received_requests')

@login_required
def student_dashboard(request):

    created_projects = Project.objects.filter(
        user=request.user
    )

    joined_projects = Project.objects.filter(
        members=request.user
    ).exclude(
        user=request.user
    ).distinct()

    sent_requests = CollaborationRequest.objects.filter(
        requester=request.user
    ).select_related(
        'project',
        'project__user'
    )

    context = {
        'created_projects': created_projects,
        'joined_projects': joined_projects,
        'sent_requests': sent_requests,
    }

    return render(
        request,
        'projects/student_dashboard.html',
        context
    )

@login_required
def notification_list(request):

    notifications = Notification.objects.filter(
        recipient=request.user
    ).select_related('sender', 'project')

    unread_count = notifications.filter(is_read=False).count()

    return render(request, 'projects/notifications.html', {
        'notifications': notifications,
        'unread_count': unread_count
    })


@login_required
def mark_notification_read(request, notification_id):

    notification = get_object_or_404(
        Notification,
        id=notification_id,
        recipient=request.user
    )

    if request.method == 'POST':
        notification.is_read = True
        notification.save()

    if notification.project:
        return redirect(
            'project_detail',
            project_id=notification.project.id
        )

    return redirect('notification_list')

def discover_projects(request):

    projects = Project.objects.select_related('user').all()

    # Search projects
    search_query = request.GET.get('q', '').strip()

    if search_query:
        projects = projects.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(category__icontains=search_query) |
            Q(required_skills__icontains=search_query)
        )

    # Category filter
    selected_category = request.GET.get('category', '')

    if selected_category:
        projects = projects.filter(
            category__icontains=selected_category
        )

    # Required skills filter
    selected_skill = request.GET.get('skill', '').strip()

    if selected_skill:
        projects = projects.filter(
            required_skills__icontains=selected_skill
        )

    # Project status filter
    selected_status = request.GET.get('status', '')

    if selected_status in ['OPEN', 'IN_PROGRESS', 'COMPLETED']:
        projects = projects.filter(status=selected_status)

    # Sorting
    sort_by = request.GET.get('sort', 'newest')

    if sort_by == 'oldest':
        projects = projects.order_by('created_at')
    elif sort_by == 'title':
        projects = projects.order_by('title')
    else:
        sort_by = 'newest'
        projects = projects.order_by('-created_at')

    categories = (
        Project.objects
        .exclude(category='')
        .values_list('category', flat=True)
        .distinct()
    )

    context = {
        'projects': projects,
        'categories': categories,
        'search_query': search_query,
        'selected_category': selected_category,
        'selected_skill': selected_skill,
        'selected_status': selected_status,
        'sort_by': sort_by,
    }

    return render(
        request,
        'projects/discover_projects.html',
        context
    )

@login_required
def message_inbox(request):

    user_messages = DirectMessage.objects.filter(
        Q(sender=request.user) | Q(receiver=request.user)
    ).select_related(
        'sender', 'receiver'
    ).order_by('-created_at')

    conversations = {}

    for message in user_messages:

        if message.sender_id == request.user.id:
            other_user = message.receiver
        else:
            other_user = message.sender

        if other_user.id not in conversations:

            unread_count = DirectMessage.objects.filter(
                sender=other_user,
                receiver=request.user,
                is_read=False
            ).count()

            conversations[other_user.id] = {
                'other_user': other_user,
                'last_message': message,
                'unread_count': unread_count,
            }

    return render(request, 'projects/message_inbox.html', {
        'conversations': list(conversations.values())
    })


@login_required
def direct_message(request, user_id):

    other_user = get_object_or_404(
        User,
        id=user_id
    )

    if other_user == request.user:
        return redirect('message_inbox')

    if request.method == 'POST':

        content = request.POST.get('content', '').strip()

        if content and len(content) <= 2000:

            DirectMessage.objects.create(
                sender=request.user,
                receiver=other_user,
                content=content
            )

        return redirect('direct_message', user_id=other_user.id)

    # Mark received messages as read
    DirectMessage.objects.filter(
        sender=other_user,
        receiver=request.user,
        is_read=False
    ).update(is_read=True)

    chat_messages = DirectMessage.objects.filter(
        Q(sender=request.user, receiver=other_user) |
        Q(sender=other_user, receiver=request.user)
    ).select_related(
        'sender', 'receiver'
    ).order_by('created_at')

    return render(request, 'projects/direct_message.html', {
        'other_user': other_user,
        'chat_messages': chat_messages
    })
@login_required
def toggle_project_bookmark(request, project_id):
    project = get_object_or_404(Project, id=project_id)

    if request.method == 'POST':
        bookmark, created = ProjectBookmark.objects.get_or_create(
            user=request.user,
            project=project
        )

        if not created:
            bookmark.delete()

    return redirect(request.POST.get('next', 'saved_projects'))


@login_required
def saved_projects(request):
    bookmarks = ProjectBookmark.objects.filter(
        user=request.user
    ).select_related(
        'project',
        'project__user'
    )

    return render(request, 'projects/saved_projects.html', {
        'bookmarks': bookmarks
    })

@login_required
def submit_project_review(request, project_id, user_id):

    project = get_object_or_404(Project, id=project_id)

    reviewee = get_object_or_404(User, id=user_id)

    # Only project participants can review each other.
    participants = list(project.members.all())

    if project.user not in participants:
        participants.append(project.user)

    if request.user not in participants or reviewee not in participants:
        return redirect('project_detail', project_id=project.id)

    # Students cannot review themselves.
    if request.user == reviewee:
        return redirect('project_detail', project_id=project.id)

    if request.method == 'POST':
        form = ProjectReviewForm(request.POST)

        if form.is_valid():
            review, created = ProjectReview.objects.get_or_create(
                project=project,
                reviewer=request.user,
                reviewee=reviewee,
                defaults={
                    'rating': form.cleaned_data['rating'],
                    'feedback': form.cleaned_data['feedback']
                }
            )

            if created:
                Notification.objects.create(
                    recipient=reviewee,
                    sender=request.user,
                    project=project,
                    message=(
                        request.user.username
                        + ' reviewed your contribution to '
                        + project.title
                    )
                )

            return redirect('project_detail', project_id=project.id)

    else:
        form = ProjectReviewForm()

    return render(request, 'projects/submit_review.html', {
        'project': project,
        'reviewee': reviewee,
        'form': form
    })


@login_required
def received_reviews(request):
    reviews = ProjectReview.objects.filter(
        reviewee=request.user
    ).select_related(
        'project',
        'reviewer'
    )

    review_count = reviews.count()

    average_rating = None

    if review_count:
        average_rating = round(
            sum(review.rating for review in reviews) / review_count,
            1
        )

    return render(request, 'projects/received_reviews.html', {
        'reviews': reviews,
        'review_count': review_count,
        'average_rating': average_rating
    })

@login_required
def smart_matches(request):
    # Get skills offered by the currently logged-in student
    offered_skills = Skill.objects.filter(
        user=request.user,
        skill_type='OFFER',
        is_active=True
    )

    # Normalize skill names for comparison
    student_skills = {
        skill.title.strip().lower()
        for skill in offered_skills
        if skill.title.strip()
    }

    recommendations = []

    # Only recommend projects that are open and not created by the student
    open_projects = Project.objects.filter(
        status='OPEN'
    ).exclude(
        user=request.user
    ).select_related(
        'user'
    ).prefetch_related(
        'members'
    )

    for project in open_projects:

        # Skip projects where the student is already a member
        if project.members.filter(id=request.user.id).exists():
            continue

        # Convert comma-separated project requirements into a list
        required_skills = {
            skill.strip().lower()
            for skill in re.split(r'[,;/\n]+', project.required_skills)
            if skill.strip()
        }

        if not required_skills:
            continue

        # Find common skills
        matched_skills = student_skills.intersection(required_skills)

        if matched_skills:
            match_percentage = round(
                (len(matched_skills) / len(required_skills)) * 100
            )

            recommendations.append({
                'project': project,
                'matched_skills': sorted(matched_skills),
                'match_percentage': match_percentage,
                'matched_count': len(matched_skills),
                'required_count': len(required_skills),
            })

    # Show the strongest matches first
    recommendations.sort(
        key=lambda item: item['match_percentage'],
        reverse=True
    )

    context = {
        'recommendations': recommendations,
        'offered_skills': offered_skills,
    }

    return render(
        request,
        'projects/smart_matches.html',
        context
    )
@staff_member_required
def admin_dashboard(request):

    # User statistics
    total_users = User.objects.count()
    recent_users = User.objects.order_by('-date_joined')[:5]

    # Project statistics
    total_projects = Project.objects.count()
    open_projects = Project.objects.filter(status='OPEN').count()
    in_progress_projects = Project.objects.filter(status='IN_PROGRESS').count()
    completed_projects = Project.objects.filter(status='COMPLETED').count()

    # Skill statistics
    total_skills = Skill.objects.count()
    offered_skills = Skill.objects.filter(skill_type='OFFER').count()
    requested_skills = Skill.objects.filter(skill_type='REQUEST').count()

    # Collaboration statistics
    total_requests = CollaborationRequest.objects.count()
    pending_requests = CollaborationRequest.objects.filter(
        status='PENDING'
    ).count()
    accepted_requests = CollaborationRequest.objects.filter(
        status='ACCEPTED'
    ).count()
    rejected_requests = CollaborationRequest.objects.filter(
        status='REJECTED'
    ).count()

    # Other platform statistics
    total_reviews = ProjectReview.objects.count()
    average_rating = ProjectReview.objects.aggregate(
        average=Avg('rating')
    )['average'] or 0

    total_messages = DirectMessage.objects.count()
    total_bookmarks = ProjectBookmark.objects.count()
    total_notifications = Notification.objects.count()

    # Recent activity
    recent_projects = Project.objects.select_related(
        'user'
    ).order_by('-created_at')[:5]

    recent_requests = CollaborationRequest.objects.select_related(
        'requester', 'project'
    ).order_by('-created_at')[:5]

    # Project status chart
    project_status_data = [
        {
            'label': 'Open',
            'count': open_projects,
            'percentage': round(open_projects / total_projects * 100)
            if total_projects else 0,
        },
        {
            'label': 'In Progress',
            'count': in_progress_projects,
            'percentage': round(in_progress_projects / total_projects * 100)
            if total_projects else 0,
        },
        {
            'label': 'Completed',
            'count': completed_projects,
            'percentage': round(completed_projects / total_projects * 100)
            if total_projects else 0,
        },
    ]

    # Collaboration request chart
    request_status_data = [
        {
            'label': 'Pending',
            'count': pending_requests,
            'percentage': round(pending_requests / total_requests * 100)
            if total_requests else 0,
        },
        {
            'label': 'Accepted',
            'count': accepted_requests,
            'percentage': round(accepted_requests / total_requests * 100)
            if total_requests else 0,
        },
        {
            'label': 'Rejected',
            'count': rejected_requests,
            'percentage': round(rejected_requests / total_requests * 100)
            if total_requests else 0,
        },
    ]

    context = {
        'total_users': total_users,
        'recent_users': recent_users,

        'total_projects': total_projects,
        'open_projects': open_projects,
        'in_progress_projects': in_progress_projects,
        'completed_projects': completed_projects,

        'total_skills': total_skills,
        'offered_skills': offered_skills,
        'requested_skills': requested_skills,

        'total_requests': total_requests,
        'pending_requests': pending_requests,
        'accepted_requests': accepted_requests,
        'rejected_requests': rejected_requests,

        'total_reviews': total_reviews,
        'average_rating': round(average_rating, 1),

        'total_messages': total_messages,
        'total_bookmarks': total_bookmarks,
        'total_notifications': total_notifications,

        'recent_projects': recent_projects,
        'recent_requests': recent_requests,

        'project_status_data': project_status_data,
        'request_status_data': request_status_data,
    }

    return render(request, 'projects/admin_dashboard.html', context)

