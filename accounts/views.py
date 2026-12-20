
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Avg
from projects.models import Project, ProjectReview
from skills.models import Skill
from .forms import RegisterForm, ProfileForm
from .models import Profile


def home(request):

    data = {
        'student_name': 'Pranit',
        'project_name': 'SkillBridge',
        'course': 'Information Technology',
        'year': 'Final Year',
        'total_students': 150,
        'college_name': 'PRMITR'
    }

    return render(request, 'accounts/home.html', data)


def register(request):

    if request.method == 'POST':

        form = RegisterForm(request.POST)

        if form.is_valid():

            user = form.save()

            login(request, user)

            return redirect('home')

    else:

        form = RegisterForm()

    return render(
        request,
        'accounts/registration/register.html',
        {'form': form}
    )


def user_login(request):

    if request.method == 'POST':

        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():

            user = form.get_user()

            login(request, user)

            return redirect('home')

    else:

        form = AuthenticationForm()

    return render(
        request,
        'accounts/registration/login.html',
        {'form': form}
    )


def user_logout(request):

    if request.method == 'POST':

        logout(request)

    return redirect('home')


@login_required
def profile(request):

    student_profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    return render(
        request,
        'accounts/profile.html',
        {'profile': student_profile}
    )


@login_required
def edit_profile(request):

    student_profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':

        form = ProfileForm(
            request.POST,
            request.FILES,
            instance=student_profile
        )

        if form.is_valid():

            form.save()

            return redirect('profile')

    else:

        form = ProfileForm(instance=student_profile)

    return render(
        request,
        'accounts/edit_profile.html',
        {'form': form}
    )

def public_student_profile(request, username):

    student = get_object_or_404(User, username=username)

    # Get student's existing profile
    student_profile = getattr(student, 'profile', None)

    # Projects created by the student
    created_projects = Project.objects.filter(
        user=student
    )

    # Projects joined by the student
    joined_projects = Project.objects.filter(
        members=student
    ).exclude(
        user=student
    ).distinct()

    # Student's active skills
    student_skills = Skill.objects.filter(
        user=student,
        is_active=True
    )

    # Reviews received
    reviews = ProjectReview.objects.filter(
        reviewee=student
    ).select_related(
        'reviewer',
        'project'
    )

    review_stats = reviews.aggregate(
        average=Avg('rating')
    )

    average_rating = review_stats['average']

    if average_rating is not None:
        average_rating = round(average_rating, 1)

    context = {
        'student': student,
        'student_profile': student_profile,
        'created_projects': created_projects,
        'joined_projects': joined_projects,
        'student_skills': student_skills,
        'reviews': reviews,
        'average_rating': average_rating,
        'review_count': reviews.count(),
    }

    return render(
        request,
        'accounts/public_student_profile.html',
        context
    )
