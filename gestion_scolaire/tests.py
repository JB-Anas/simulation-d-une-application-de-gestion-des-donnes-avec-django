from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from gestion_scolaire.models import Matiere, Note, Absence, DemandeDocument, Reclamation, Convocation, ChatMessage
from decimal import Decimal
import datetime

User = get_user_model()

class ScolaireModelsTestCase(TestCase):
    def setUp(self):
        # Create users
        self.teacher = User.objects.create_user(
            username='teacher1', email='teacher1@mail.com', password='pwd', role='teacher'
        )
        self.student = User.objects.create_user(
            username='student1', email='student1@mail.com', password='pwd', role='student'
        )
        self.matiere = Matiere.objects.create(
            nom='Mathématiques',
            coefficient=4.0,
            enseignant=self.teacher
        )
        
    def test_user_roles(self):
        self.assertTrue(self.teacher.is_teacher())
        self.assertFalse(self.teacher.is_student())
        self.assertTrue(self.student.is_student())
        self.assertFalse(self.student.is_teacher())

    def test_matiere_creation(self):
        self.assertEqual(self.matiere.nom, 'Mathématiques')
        self.assertEqual(self.matiere.coefficient, 4.0)

    def test_absence_creation(self):
        abs_record = Absence.objects.create(
            etudiant=self.student,
            matiere=self.matiere,
            date_absence=datetime.date.today(),
            justifiee=False
        )
        self.assertEqual(abs_record.etudiant, self.student)
        self.assertFalse(abs_record.justifiee)

    def test_demande_document(self):
        req = DemandeDocument.objects.create(
            etudiant=self.student,
            type_document='certificat',
            statut='en_attente'
        )
        self.assertEqual(req.type_document, 'certificat')
        self.assertEqual(req.statut, 'en_attente')


class ScolaireViewsTestCase(TestCase):
    def setUp(self):
        self.student = User.objects.create_user(
            username='student_test', email='student_test@mail.com', password='password123', role='student',
            first_name='Jean', last_name='Dupont'
        )
        self.teacher = User.objects.create_user(
            username='teacher_test', email='teacher_test@mail.com', password='password123', role='teacher',
            first_name='Pierre', last_name='Martin'
        )
        self.admin = User.objects.create_user(
            username='admin_test', email='admin_test@mail.com', password='password123', role='admin',
            first_name='Admin', last_name='Scolaire'
        )
        self.inactive_user = User.objects.create_user(
            username='inactive_test', email='inactive@mail.com', password='password123', role='student', is_active=False
        )

    def test_login_page_renders(self):
        response = self.client.get(reverse('connexion'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Connectez-vous à votre espace personnel")

    def test_dashboard_redirects_anonymous(self):
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 302)

    def test_deactivated_user_login_fail(self):
        # Trying to login with a deactivated account should fail
        response = self.client.post(reverse('connexion'), {
            'identifier': 'inactive_test',
            'password': 'password123'
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Votre compte a été désactivé")

    def test_admin_edit_user(self):
        self.client.login(username='admin_test', password='password123')
        url = reverse('admin_edit_user', args=[self.student.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        
        # Post request to update email and name
        post_data = {
            'username': 'student_test',
            'email': 'new_student_email@mail.com',
            'first_name': 'Jean-Marc',
            'last_name': 'Dupont',
            'role': 'student'
        }
        response = self.client.post(url, post_data)
        self.assertRedirects(response, reverse('admin_users'))
        self.student.refresh_from_db()
        self.assertEqual(self.student.email, 'new_student_email@mail.com')
        self.assertEqual(self.student.first_name, 'Jean-Marc')

    def test_admin_edit_matiere(self):
        self.client.login(username='admin_test', password='password123')
        matiere = Matiere.objects.create(nom='Physique', coefficient=3.0, enseignant=self.teacher)
        url = reverse('admin_edit_matiere', args=[matiere.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        
        # Update coefficient
        post_data = {
            'nom': 'Physique Appliquée',
            'coefficient': 4.0,
            'enseignant': self.teacher.id
        }
        response = self.client.post(url, post_data)
        self.assertRedirects(response, reverse('admin_matieres'))
        matiere.refresh_from_db()
        self.assertEqual(matiere.nom, 'Physique Appliquée')
        self.assertEqual(matiere.coefficient, 4.0)

    def test_teacher_edit_note(self):
        self.client.login(username='teacher_test', password='password123')
        matiere = Matiere.objects.create(nom='Physique', coefficient=3.0, enseignant=self.teacher)
        note_obj = Note.objects.create(etudiant=self.student, matiere=matiere, note=Decimal('12.50'))
        
        url = reverse('teacher_edit_note', args=[note_obj.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        
        # Modify the note to 15.00
        post_data = {
            'etudiant': self.student.id,
            'matiere': matiere.id,
            'note': '15.00'
        }
        response = self.client.post(url, post_data)
        self.assertRedirects(response, reverse('teacher_notes'))
        note_obj.refresh_from_db()
        self.assertEqual(note_obj.note, Decimal('15.00'))

    def test_teacher_edit_note_denied(self):
        # Create a second teacher and a subject assigned to them
        other_teacher = User.objects.create_user(
            username='teacher_other', email='other@mail.com', password='password123', role='teacher'
        )
        matiere = Matiere.objects.create(nom='Physique', coefficient=3.0, enseignant=other_teacher)
        note_obj = Note.objects.create(etudiant=self.student, matiere=matiere, note=Decimal('12.50'))
        
        # Login as self.teacher (not other_teacher)
        self.client.login(username='teacher_test', password='password123')
        url = reverse('teacher_edit_note', args=[note_obj.id])
        
        # Should return 404 since teacher_test doesn't teach this subject
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_student_edit_reclamation(self):
        self.client.login(username='student_test', password='password123')
        matiere = Matiere.objects.create(nom='Physique', coefficient=3.0, enseignant=self.teacher)
        note_obj = Note.objects.create(etudiant=self.student, matiere=matiere, note=Decimal('12.50'))
        reclamation = Reclamation.objects.create(etudiant=self.student, note=note_obj, message="Message initial", statut='en_attente')
        
        url = reverse('student_edit_reclamation', args=[reclamation.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        
        # Edit reclamation message
        post_data = {
            'message': 'Nouveau message de réclamation explicatif.'
        }
        response = self.client.post(url, post_data)
        self.assertRedirects(response, reverse('student_notes'))
        reclamation.refresh_from_db()
        self.assertEqual(reclamation.message, 'Nouveau message de réclamation explicatif.')

    def test_student_edit_reclamation_denied(self):
        self.client.login(username='student_test', password='password123')
        matiere = Matiere.objects.create(nom='Physique', coefficient=3.0, enseignant=self.teacher)
        note_obj = Note.objects.create(etudiant=self.student, matiere=matiere, note=Decimal('12.50'))
        # Create a reclamation that is already approved
        reclamation = Reclamation.objects.create(etudiant=self.student, note=note_obj, message="Initial", statut='approuve')
        
        url = reverse('student_edit_reclamation', args=[reclamation.id])
        response = self.client.post(url, {'message': 'Essayer de modifier'})
        
        # Should redirect with warning, not allow edits
        self.assertRedirects(response, reverse('student_notes'))
        reclamation.refresh_from_db()
        self.assertEqual(reclamation.message, 'Initial')

    def test_student_edit_document(self):
        self.client.login(username='student_test', password='password123')
        demande = DemandeDocument.objects.create(etudiant=self.student, type_document='certificat', statut='en_attente')
        
        url = reverse('student_edit_document', args=[demande.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        
        post_data = {
            'type_document': 'releve'
        }
        response = self.client.post(url, post_data)
        self.assertRedirects(response, reverse('student_documents'))
        demande.refresh_from_db()
        self.assertEqual(demande.type_document, 'releve')

    def test_student_edit_document_denied(self):
        self.client.login(username='student_test', password='password123')
        demande = DemandeDocument.objects.create(etudiant=self.student, type_document='certificat', statut='rejete')
        
        url = reverse('student_edit_document', args=[demande.id])
        response = self.client.post(url, {'type_document': 'releve'})
        
        self.assertRedirects(response, reverse('student_documents'))
        demande.refresh_from_db()
        self.assertEqual(demande.type_document, 'certificat')
