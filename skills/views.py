
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required

from .models import Skill
from .forms import SkillForm


def skill_list(request):

    skills = Skill.objects.filter(
        is_active=True
    ).select_related('user')

    skill_type = request.GET.get('type')
    search_query = request.GET.get('search')

    if skill_type in ['OFFER', 'REQUEST']:
        skills = skills.filter(skill_type=skill_type)

    if search_query:
        skills = skills.filter(title__icontains=search_query)

    return render(request, 'skills/skill_list.html', {
        'skills': skills,
        'search_query': search_query,
        'selected_type': skill_type,
    })


@login_required
def add_skill(request):

    if request.method == 'POST':

        form = SkillForm(request.POST)

        if form.is_valid():

            skill = form.save(commit=False)
            skill.user = request.user
            skill.save()

            return redirect('skill_list')

    else:
        form = SkillForm()

    return render(request, 'skills/add_skill.html', {
        'form': form
    })


@login_required
def edit_skill(request, skill_id):

    skill = get_object_or_404(
        Skill,
        id=skill_id,
        user=request.user
    )

    if request.method == 'POST':

        form = SkillForm(request.POST, instance=skill)

        if form.is_valid():
            form.save()
            return redirect('skill_list')

    else:
        form = SkillForm(instance=skill)

    return render(request, 'skills/edit_skill.html', {
        'form': form,
        'skill': skill
    })


@login_required
def delete_skill(request, skill_id):

    skill = get_object_or_404(
        Skill,
        id=skill_id,
        user=request.user
    )

    if request.method == 'POST':
        skill.delete()

    return redirect('skill_list')
