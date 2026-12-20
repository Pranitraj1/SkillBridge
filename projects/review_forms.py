
from django import forms
from .models import ProjectReview


class ProjectReviewForm(forms.ModelForm):

    class Meta:
        model = ProjectReview
        fields = ['rating', 'feedback']

        widgets = {
            'rating': forms.Select(
                attrs={'class': 'review-input'}
            ),

            'feedback': forms.Textarea(
                attrs={
                    'class': 'review-input',
                    'rows': 5,
                    'placeholder': 'Share your experience working with this student...'
                }
            ),
        }
