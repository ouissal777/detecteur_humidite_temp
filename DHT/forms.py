from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password

from .models import Profile


class AccountForm(forms.Form):
    first_name = forms.CharField(label="Nom complet", max_length=60)
    username = forms.CharField(label="Identifiant", max_length=40)
    password = forms.CharField(label="Mot de passe", widget=forms.PasswordInput)
    role = forms.ChoiceField(label="Rôle", choices=Profile.ROLES, initial="agent")

    def clean_username(self):
        u = self.cleaned_data["username"].strip()
        if User.objects.filter(username__iexact=u).exists():
            raise forms.ValidationError("Cet identifiant existe déjà.")
        return u

    def clean_password(self):
        p = self.cleaned_data["password"]
        validate_password(p)
        return p

    def save(self):
        d = self.cleaned_data
        user = User.objects.create_user(d["username"], password=d["password"], first_name=d["first_name"])
        Profile.objects.create(user=user, role=d["role"])
        return user
