from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


class UtilisateurManager(BaseUserManager):
    def create_user(self, email, nom, role='etudiant', password=None):
        if not email:
            raise ValueError('Une adresse email est requise.')
        email = self.normalize_email(email)
        user = self.model(email=email, nom=nom, role=role)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, nom, password, role='administrateur'):
        user = self.create_user(email=email, nom=nom, role=role, password=password)
        user.is_staff = True
        user.is_superuser = True
        user.save(using=self._db)
        return user


class Utilisateur(AbstractBaseUser, PermissionsMixin):
    ROLES = [
        ('administrateur', 'Administrateur'),
        ('etudiant', 'Étudiant'),
        ('enseignant', 'Enseignant'),
    ]

    email = models.EmailField(unique=True, verbose_name='Adresse email')
    nom = models.CharField(max_length=150, verbose_name='Nom complet')
    role = models.CharField(max_length=20, choices=ROLES, default='etudiant', verbose_name='Rôle')
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_creation = models.DateTimeField(auto_now_add=True, verbose_name='Date de création')

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['nom']

    objects = UtilisateurManager()

    class Meta:
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'

    def __str__(self):
        return f'{self.nom} ({self.get_role_display()})'

    @property
    def is_admin(self):
        return self.role == 'administrateur'

    @property
    def is_etudiant(self):
        return self.role == 'etudiant'

    @property
    def is_enseignant(self):
        return self.role == 'enseignant'


class Note(models.Model):
    etudiant = models.ForeignKey(
        Utilisateur,
        on_delete=models.CASCADE,
        related_name='notes',
        limit_choices_to={'role': 'etudiant'},
        verbose_name='Étudiant',
    )
    valeur = models.FloatField(verbose_name='Note (/20)')
    matiere = models.CharField(max_length=100, default='Général', verbose_name='Matière')
    ajoute_par = models.ForeignKey(
        Utilisateur,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notes_ajoutees',
        limit_choices_to={'role': 'enseignant'},
        verbose_name='Ajouté par',
    )
    date_ajout = models.DateTimeField(auto_now_add=True, verbose_name='Date')

    class Meta:
        verbose_name = 'Note'
        verbose_name_plural = 'Notes'
        ordering = ['-date_ajout']

    def __str__(self):
        return f'{self.etudiant.nom} — {self.matiere}: {self.valeur}/20'
