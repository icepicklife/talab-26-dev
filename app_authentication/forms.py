from django import forms
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm


class CustomAuthForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(
            attrs={
                'class': 'username-input',
                'placeholder': 'Username',
            }
        ),
        label='',
    )

    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                'class': 'password-input',
                'placeholder': 'Password',
            }
        ),
        label='',
    )


class CustomChangePassForm(PasswordChangeForm):
    old_password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                'class': 'old-password-input',
                'placeholder': 'Old Password',
            }
        ),
        label='',
        strip=False,
    )

    new_password1 = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                'class': 'new-password-input',
                'placeholder': 'New Password',
            }
        ),
        label='',
        strip=False,
    )

    new_password2 = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                'class': 'confirm-password-input',
                'placeholder': 'Confirm Password',
            }
        ),
        label='',
        strip=False,
    )
