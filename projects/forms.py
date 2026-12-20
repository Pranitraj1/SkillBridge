
from django import forms
from .models import Project, CollaborationRequest


class ProjectForm(forms.ModelForm):

    class Meta:
        model = Project

        fields = [
            'title',
            'description',
            'category',
            'required_skills',
            'team_size',
            'status',
        ]

        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'Example: AI-Based Career Recommendation System'
            }),

            'description': forms.Textarea(attrs={
                'rows': 5,
                'placeholder': 'Describe your project idea and its objectives...'
            }),

            'category': forms.TextInput(attrs={
                'placeholder': 'Example: Web Development, AI/ML'
            }),

            'required_skills': forms.TextInput(attrs={
                'placeholder': 'Example: Python, Django, HTML, CSS, SQL'
            }),

            'team_size': forms.NumberInput(attrs={
                'min': 2,
                'max': 20,
                'placeholder': 'Maximum team members'
            }),

            'status': forms.Select(),
        }


class CollaborationRequestForm(forms.ModelForm):

    class Meta:
        model = CollaborationRequest

        fields = ['message']

        widgets = {
            'message': forms.Textarea(attrs={
                'rows': 5,
                'placeholder': 'Explain why you want to join this project and what skills you can contribute...'
            }),
        }
