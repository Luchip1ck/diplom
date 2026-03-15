from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Profile

class RegisterForm(UserCreationForm):
    full_name = forms.CharField(max_length=200, label="ФИО")
    gender = forms.ChoiceField(choices=Profile.GENDER_CHOICES, label="Пол")
    age = forms.IntegerField(label="Возраст")
    position = forms.CharField(max_length=100, label="Должность")
    salary = forms.DecimalField(label="Зарплата")

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit)
        Profile.objects.create(
            user=user,
            full_name=self.cleaned_data['full_name'],
            gender=self.cleaned_data['gender'],
            age=self.cleaned_data['age'],
            position=self.cleaned_data['position'],
            salary=self.cleaned_data['salary'],
        )
        return user

class LoginForm(forms.Form):
    username = forms.CharField(
        label="Имя пользователя",
        widget=forms.TextInput(attrs={'placeholder': 'username'})
    )
    password = forms.CharField(
        label="Пароль",
        widget=forms.PasswordInput(attrs={'placeholder': '••••••••'})
    )