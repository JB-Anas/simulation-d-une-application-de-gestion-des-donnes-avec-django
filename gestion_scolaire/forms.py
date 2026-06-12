from django import forms
from django.contrib.auth import get_user_model
from gestion_scolaire.models import Matiere, Note, DemandeDocument, Reclamation, Convocation
from django.core.exceptions import ValidationError

User = get_user_model()

class UtilisateurCreationForm(forms.ModelForm):
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Mot de passe'}),
        label="Mot de passe"
    )
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'role']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': "Nom d'utilisateur"}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Prénom'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom'}),
            'role': forms.Select(attrs={'class': 'form-select'}),
        }

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError("Cette adresse email est déjà associée à un compte.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
        return user

class UtilisateurEditionForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'role']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'role': forms.Select(attrs={'class': 'form-select'}),
        }

class MatiereCreationForm(forms.ModelForm):
    class Meta:
        model = Matiere
        fields = ['nom', 'coefficient', 'enseignant']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom de la matière'}),
            'coefficient': forms.NumberInput(attrs={'class': 'form-control', 'min': '0.1', 'step': '0.1'}),
            'enseignant': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['enseignant'].queryset = User.objects.filter(role='teacher')

class SaisirNoteForm(forms.ModelForm):
    class Meta:
        model = Note
        fields = ['etudiant', 'matiere', 'note']
        widgets = {
            'etudiant': forms.Select(attrs={'class': 'form-select'}),
            'matiere': forms.Select(attrs={'class': 'form-select'}),
            'note': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'max': '20', 'step': '0.25'}),
        }

    def __init__(self, *args, **kwargs):
        teacher = kwargs.pop('teacher', None)
        super().__init__(*args, **kwargs)
        self.fields['etudiant'].queryset = User.objects.filter(role='student')
        
        if teacher:
            self.fields['matiere'].queryset = Matiere.objects.filter(enseignant=teacher)
        else:
            self.fields['matiere'].queryset = Matiere.objects.all()

class DemandeDocumentForm(forms.ModelForm):
    class Meta:
        model = DemandeDocument
        fields = ['type_document']
        widgets = {
            'type_document': forms.Select(attrs={'class': 'form-select'}),
        }

class ReclamationForm(forms.ModelForm):
    class Meta:
        model = Reclamation
        fields = ['message']
        widgets = {
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Expliquez en détail le motif de votre réclamation...'}),
        }

class ConvocationForm(forms.ModelForm):
    class Meta:
        model = Convocation
        fields = ['message']
        widgets = {
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Veuillez vous présenter à mon bureau...'}),
        }
