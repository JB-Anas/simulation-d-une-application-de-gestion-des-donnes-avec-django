"""
Management command: python manage.py setup_demo
Creates demo users and sample grades so the app is usable immediately.
"""
from django.core.management.base import BaseCommand
from core.models import Utilisateur, Note


DEMO_USERS = [
    {'email': 'admin@mail.com',   'nom': 'Admin Principal',  'role': 'administrateur', 'password': 'admin123'},
    {'email': 'sara@mail.com',    'nom': 'Sara Enseignante', 'role': 'enseignant',     'password': 'sara123'},
    {'email': 'ali@mail.com',     'nom': 'Ali Etudiant',     'role': 'etudiant',       'password': 'ali123'},
    {'email': 'fatima@mail.com',  'nom': 'Fatima Etudiante', 'role': 'etudiant',       'password': 'fatima123'},
    {'email': 'youssef@mail.com', 'nom': 'Youssef Etudiant', 'role': 'etudiant',       'password': 'youssef123'},
]

DEMO_NOTES = [
    ('ali@mail.com',     'Mathematiques', 15.5, 'sara@mail.com'),
    ('ali@mail.com',     'Physique',      13.0, 'sara@mail.com'),
    ('ali@mail.com',     'Informatique',  18.0, 'sara@mail.com'),
    ('fatima@mail.com',  'Mathematiques', 17.0, 'sara@mail.com'),
    ('fatima@mail.com',  'Chimie',        14.5, 'sara@mail.com'),
    ('youssef@mail.com', 'Mathematiques', 11.0, 'sara@mail.com'),
    ('youssef@mail.com', 'Physique',       9.5, 'sara@mail.com'),
]


class Command(BaseCommand):
    help = 'Creates demo users and sample grades for testing.'

    def safe_write(self, msg):
        encoded = msg.encode('ascii', errors='replace').decode('ascii')
        self.stdout.write(encoded)

    def handle(self, *args, **options):
        self.safe_write('\n=== Setup des donnees de demonstration ===\n')

        created_users = {}
        for data in DEMO_USERS:
            email = data['email']
            if Utilisateur.objects.filter(email=email).exists():
                user = Utilisateur.objects.get(email=email)
                self.safe_write(f'  -> Existe deja : {email}')
            else:
                user = Utilisateur.objects.create_user(
                    email=data['email'],
                    nom=data['nom'],
                    role=data['role'],
                    password=data['password'],
                )
                if data['role'] == 'administrateur':
                    user.is_staff = True
                    user.save()
                self.safe_write(f'  [OK] Cree : {email} ({data["role"]})')
            created_users[email] = user

        self.safe_write('')
        for etudiant_email, matiere, valeur, enseignant_email in DEMO_NOTES:
            etudiant = created_users.get(etudiant_email)
            enseignant = created_users.get(enseignant_email)
            if etudiant and enseignant:
                if not Note.objects.filter(etudiant=etudiant, matiere=matiere).exists():
                    Note.objects.create(
                        etudiant=etudiant,
                        matiere=matiere,
                        valeur=valeur,
                        ajoute_par=enseignant,
                    )
                    self.safe_write(f'  [NOTE] {etudiant.nom} -- {matiere} : {valeur}/20')

        self.safe_write('\n[OK] Donnees de demonstration prets!\n')
        self.safe_write('Comptes de test :')
        self.safe_write('  Admin      -> admin@mail.com   / admin123')
        self.safe_write('  Enseignant -> sara@mail.com    / sara123')
        self.safe_write('  Etudiant   -> ali@mail.com     / ali123')
        self.safe_write('  Etudiant   -> fatima@mail.com  / fatima123')
        self.safe_write('  Etudiant   -> youssef@mail.com / youssef123\n')
