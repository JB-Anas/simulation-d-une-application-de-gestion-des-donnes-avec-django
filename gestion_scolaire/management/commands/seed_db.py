from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from gestion_scolaire.models import Matiere, Note, Absence, DemandeDocument, Reclamation, Convocation, ChatMessage
from decimal import Decimal
import datetime

User = get_user_model()

class Command(BaseCommand):
    help = 'Pre-populates the database with default test users, courses, grades, absences, and chat logs.'

    def handle(self, *args, **options):
        self.stdout.write('Seeding database...')

        # Delete existing data to start clean
        ChatMessage.objects.all().delete()
        Convocation.objects.all().delete()
        Reclamation.objects.all().delete()
        DemandeDocument.objects.all().delete()
        Absence.objects.all().delete()
        Note.objects.all().delete()
        Matiere.objects.all().delete()
        User.objects.all().delete()

        # Create Admin
        admin_user = User.objects.create_superuser(
            username='admin',
            email='admin@mail.com',
            first_name='Admin',
            last_name='Scolaire',
            role='admin'
        )
        admin_user.set_password('123')
        admin_user.save()
        self.stdout.write(self.style.SUCCESS('Created Admin: admin@mail.com / 123'))

        # Create Teacher
        teacher_user = User.objects.create_user(
            username='sara',
            email='sara@mail.com',
            first_name='Sara',
            last_name='El Mansouri',
            role='teacher'
        )
        teacher_user.set_password('xyz')
        teacher_user.save()
        self.stdout.write(self.style.SUCCESS('Created Teacher: sara@mail.com / xyz'))

        # Create Student
        student_user = User.objects.create_user(
            username='ali',
            email='ali@mail.com',
            first_name='Ali',
            last_name='Amrani',
            role='student'
        )
        student_user.set_password('abc')
        student_user.save()
        self.stdout.write(self.style.SUCCESS('Created Student: ali@mail.com / abc'))

        # Create Subjects
        python_course = Matiere.objects.create(
            nom='Programmation Python',
            coefficient=3.0,
            enseignant=teacher_user
        )
        algo_course = Matiere.objects.create(
            nom='Algorithmique & Structures de Données',
            coefficient=2.0,
            enseignant=teacher_user
        )
        math_course = Matiere.objects.create(
            nom='Mathématiques Discrètes',
            coefficient=4.0,
            enseignant=None  # No teacher initially
        )
        self.stdout.write(self.style.SUCCESS('Created Subjects: Python (coeff 3.0), Algo (coeff 2.0), Math (coeff 4.0)'))

        # Create Grades
        note_python = Note.objects.create(
            etudiant=student_user,
            matiere=python_course,
            note=Decimal('18.50')
        )
        note_algo = Note.objects.create(
            etudiant=student_user,
            matiere=algo_course,
            note=Decimal('14.00')
        )
        self.stdout.write(self.style.SUCCESS('Seeded default grades for Student Ali.'))

        # Create Absences
        Absence.objects.create(
            etudiant=student_user,
            matiere=math_course,
            date_absence=datetime.date(2026, 6, 8),
            justifiee=False
        )
        Absence.objects.create(
            etudiant=student_user,
            matiere=python_course,
            date_absence=datetime.date(2026, 6, 9),
            justifiee=True,
            motif="Rendez-vous médical, certificat fourni."
        )
        self.stdout.write(self.style.SUCCESS('Seeded mock absences for Ali.'))

        # Create Document Requests
        DemandeDocument.objects.create(
            etudiant=student_user,
            type_document='certificat',
            statut='approuve'
        )
        DemandeDocument.objects.create(
            etudiant=student_user,
            type_document='releve',
            statut='en_attente'
        )
        self.stdout.write(self.style.SUCCESS('Seeded mock document requests.'))

        # Create Reclamations
        Reclamation.objects.create(
            etudiant=student_user,
            note=note_algo,
            message="Je pense qu'il y a eu une erreur de calcul dans ma note finale de projet.",
            statut='en_attente'
        )
        self.stdout.write(self.style.SUCCESS('Seeded mock score reclamation.'))

        # Create Convocations (Desk Summons)
        Convocation.objects.create(
            sender=admin_user,
            recipient=teacher_user,
            message="Merci de passer à mon bureau pour discuter de la répartition des examens."
        )
        Convocation.objects.create(
            sender=teacher_user,
            recipient=student_user,
            message="Viens me voir à la fin du cours pour parler de ton absence du 8 juin."
        )
        self.stdout.write(self.style.SUCCESS('Seeded desk summons.'))

        # Create Chat Messages
        ChatMessage.objects.create(
            sender=student_user,
            recipient=teacher_user,
            message="Bonjour Madame, j'ai une question à propos du TP de Python."
        )
        ChatMessage.objects.create(
            sender=teacher_user,
            recipient=student_user,
            message="Bonjour Ali, oui, dis-moi quel est ton problème ?"
        )
        self.stdout.write(self.style.SUCCESS('Seeded chat logs.'))
        self.stdout.write(self.style.SUCCESS('Database seeding completed successfully!'))
