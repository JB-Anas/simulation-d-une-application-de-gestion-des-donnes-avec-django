from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator

class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Administrateur'),
        ('teacher', 'Enseignant'),
        ('student', 'Étudiant'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')
    
    def is_admin(self):
        return self.role == 'admin' or self.is_superuser
        
    def is_teacher(self):
        return self.role == 'teacher'
        
    def is_student(self):
        return self.role == 'student'

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.get_role_display()})"

class Matiere(models.Model):
    nom = models.CharField(max_length=100, unique=True, verbose_name="Nom de la matière")
    coefficient = models.FloatField(default=1.0, verbose_name="Coefficient")
    enseignant = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        limit_choices_to={'role': 'teacher'}, 
        verbose_name="Enseignant",
        related_name="matieres"
    )

    def __str__(self):
        return f"{self.nom} (Coeff: {self.coefficient})"

class Note(models.Model):
    etudiant = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        limit_choices_to={'role': 'student'}, 
        related_name="notes", 
        verbose_name="Étudiant"
    )
    matiere = models.ForeignKey(
        Matiere, 
        on_delete=models.CASCADE, 
        related_name="notes", 
        verbose_name="Matière"
    )
    note = models.DecimalField(
        max_digits=4, 
        decimal_places=2, 
        validators=[MinValueValidator(0.0), MaxValueValidator(20.0)], 
        verbose_name="Note"
    )
    date_saisie = models.DateTimeField(auto_now_add=True, verbose_name="Date de saisie")

    class Meta:
        ordering = ['-date_saisie']

    def __str__(self):
        return f"{self.etudiant.get_full_name()} - {self.matiere.nom}: {self.note}"


class Absence(models.Model):
    etudiant = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        limit_choices_to={'role': 'student'}, 
        related_name="absences",
        verbose_name="Étudiant"
    )
    matiere = models.ForeignKey(
        Matiere, 
        on_delete=models.CASCADE, 
        related_name="absences",
        verbose_name="Matière"
    )
    date_absence = models.DateField(verbose_name="Date de l'absence")
    justifiee = models.BooleanField(default=False, verbose_name="Justifiée")
    motif = models.TextField(blank=True, null=True, verbose_name="Motif / Justification")

    class Meta:
        ordering = ['-date_absence']

    def __str__(self):
        status = "Justifiée" if self.justifiee else "Non justifiée"
        return f"{self.etudiant.get_full_name()} - {self.matiere.nom} le {self.date_absence} ({status})"


class DemandeDocument(models.Model):
    DOC_CHOICES = (
        ('certificat', 'Certificat de scolarité'),
        ('releve', 'Relevé de notes'),
        ('attestation', 'Attestation de réussite'),
    )
    STATUS_CHOICES = (
        ('en_attente', 'En attente'),
        ('approuve', 'Approuvé / Prêt'),
        ('rejete', 'Rejeté'),
    )
    etudiant = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        limit_choices_to={'role': 'student'},
        related_name="demandes_documents",
        verbose_name="Étudiant"
    )
    type_document = models.CharField(max_length=20, choices=DOC_CHOICES, verbose_name="Type de document")
    statut = models.CharField(max_length=15, choices=STATUS_CHOICES, default='en_attente', verbose_name="Statut")
    date_demande = models.DateTimeField(auto_now_add=True, verbose_name="Date de la demande")

    class Meta:
        ordering = ['-date_demande']

    def __str__(self):
        return f"{self.etudiant.get_full_name()} - {self.get_type_document_display()} ({self.get_statut_display()})"


class Reclamation(models.Model):
    STATUS_CHOICES = (
        ('en_attente', 'En attente'),
        ('approuve', 'Approuvé (Note modifiée)'),
        ('rejete', 'Rejeté'),
    )
    etudiant = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        limit_choices_to={'role': 'student'},
        related_name="reclamations",
        verbose_name="Étudiant"
    )
    note = models.ForeignKey(
        Note, 
        on_delete=models.CASCADE, 
        related_name="reclamations",
        verbose_name="Note contestée"
    )
    message = models.TextField(verbose_name="Explication / Motif de la réclamation")
    statut = models.CharField(max_length=15, choices=STATUS_CHOICES, default='en_attente', verbose_name="Statut")
    date_creation = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")

    class Meta:
        ordering = ['-date_creation']

    def __str__(self):
        return f"{self.etudiant.get_full_name()} - Contestation {self.note.matiere.nom} ({self.get_statut_display()})"


class Convocation(models.Model):
    STATUS_CHOICES = (
        ('en_attente', 'En attente'),
        ('lu', 'Vu / Lu'),
        ('archive', 'Archivé'),
    )
    sender = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name="convocations_envoyees",
        verbose_name="Expéditeur"
    )
    recipient = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name="convocations_recues",
        verbose_name="Destinataire"
    )
    message = models.TextField(
        default="Veuillez vous présenter à mon bureau dès que possible.", 
        verbose_name="Message de convocation"
    )
    date_sent = models.DateTimeField(auto_now_add=True, verbose_name="Date d'envoi")
    statut = models.CharField(max_length=15, choices=STATUS_CHOICES, default='en_attente', verbose_name="Statut")

    class Meta:
        ordering = ['-date_sent']

    def __str__(self):
        return f"De {self.sender.username} à {self.recipient.username} ({self.get_statut_display()})"


class ChatMessage(models.Model):
    sender = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name="messages_envoyes",
        verbose_name="Expéditeur"
    )
    recipient = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name="messages_recus",
        verbose_name="Destinataire"
    )
    message = models.TextField(verbose_name="Message")
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name="Date/Heure d'envoi")

    class Meta:
        ordering = ['timestamp']

    def __str__(self):
        return f"De {self.sender.username} à {self.recipient.username} à {self.timestamp}"
