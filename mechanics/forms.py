from django import forms
from .models import Mechanic, MechanicReview


class MechanicForm(forms.ModelForm):
    class Meta:
        model = Mechanic
        fields = ('garage_name', 'services_offered', 'location', 'phone', 'email', 'website', 'experience_years', 'profile_image')
        widgets = {
            'garage_name': forms.TextInput(attrs={'class': 'form-control'}),
            'services_offered': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'website': forms.URLInput(attrs={'class': 'form-control'}),
            'experience_years': forms.NumberInput(attrs={'class': 'form-control'}),
            'profile_image': forms.FileInput(attrs={'class': 'form-control'}),
        }


class MechanicReviewForm(forms.ModelForm):
    class Meta:
        model = MechanicReview
        fields = ('rating', 'comment')
        widgets = {
            'rating': forms.RadioSelect(choices=[(i, str(i)) for i in range(1, 6)]),
            'comment': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class MechanicFilterForm(forms.Form):
    location = forms.CharField(required=False, widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Location'
    }))
    min_rating = forms.FloatField(required=False, widget=forms.NumberInput(attrs={
        'class': 'form-control',
        'placeholder': 'Min Rating'
    }))
