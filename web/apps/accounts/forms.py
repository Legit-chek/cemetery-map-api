from django import forms


class LoginForm(forms.Form):
    username = forms.CharField(max_length=100, label="Логин")
    password = forms.CharField(widget=forms.PasswordInput, label="Пароль")
