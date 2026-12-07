from django import forms
from django.contrib.auth.models import User
from .models import Profile, Job


class RegisterForm(forms.Form):
    username = forms.CharField(max_length=50)
    display_name = forms.CharField(max_length=100)
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)
    confirm_password = forms.CharField(widget=forms.PasswordInput)
    user_type = forms.ChoiceField(choices=Profile.USER_TYPES)

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError('This username is already taken.')
        return username

    def clean(self):
        data = super().clean()
        if data.get('password') != data.get('confirm_password'):
            raise forms.ValidationError('Passwords do not match.')
        return data

class LoginForm(forms.Form):
    username = forms.CharField() 
    password = forms.CharField(widget=forms.PasswordInput)

class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['display_name', 'company_name', 'company_info', 'skills', 'resume']

    def __init__(self, *args, user_type='jobseeker', **kwargs):
        super().__init__(*args, **kwargs)
        if user_type == 'recruiter':
            del self.fields['skills']
            del self.fields['resume']
        else:
            del self.fields['company_name']
            del self.fields['company_info']


class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = ['title', 'openings', 'category', 'description', 'skills']
