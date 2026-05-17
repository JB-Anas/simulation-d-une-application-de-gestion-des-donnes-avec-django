from django import forms
from .models import Utilisateur, Note


class LoginForm(forms.Form):
    email = forms.EmailField(
        label='Adresse email',
        widget=forms.EmailInput(attrs={
            'placeholder': 'votre@email.com',
            'class': 'form-input',
            'autofocus': True,
        })
    )
    password = forms.CharField(
        label='Mot de passe',
        widget=forms.PasswordInput(attrs={
            'placeholder': '••••••••',
            'class': 'form-input',
        })
    )


class UtilisateurForm(forms.ModelForm):
    password = forms.CharField(
        label='Mot de passe',
        min_length=3,
        widget=forms.PasswordInput(attrs={'class': 'form-input', 'placeholder': 'Min. 3 caractères'}),
    )

    class Meta:
        model = Utilisateur
        fields = ['nom', 'email', 'role', 'password']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Nom complet'}),
            'email': forms.EmailInput(attrs={'class': 'form-input', 'placeholder': 'email@exemple.com'}),
            'role': forms.Select(attrs={'class': 'form-input'}),
        }

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user


class NoteForm(forms.ModelForm):
    class Meta:
        model = Note
        fields = ['etudiant', 'matiere', 'valeur']
        widgets = {
            'etudiant': forms.Select(attrs={'class': 'form-input'}),
            'matiere': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Ex: Mathématiques, Physique…',
            }),
            'valeur': forms.NumberInput(attrs={
                'class': 'form-input',
                'min': 0,
                'max': 20,
                'step': 0.5,
                'placeholder': '0 — 20',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['etudiant'].queryset = Utilisateur.objects.filter(
            role='etudiant', is_active=True
        ).order_by('nom')
