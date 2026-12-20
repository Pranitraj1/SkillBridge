from django import forms
from .models import Skill


class SkillForm(forms.ModelForm):

    class Meta:
        model = Skill

        fields = [
            'title',
            'category',
            'description',
            'skill_type',
            'level'
        ]

        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'Example: Python Programming'
            }),

            'category': forms.TextInput(attrs={
                'placeholder': 'Example: Programming'
            }),

            'description': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Describe the skill and what you can offer or need...'
            }),

            'skill_type': forms.Select(),

            'level': forms.Select(),
        }
