from django.urls import path
from django.shortcuts import redirect
from gestion_scolaire import views

urlpatterns = [
    path('', lambda request: redirect('dashboard'), name='index'),
    path('connexion/', views.connexion_view, name='connexion'),
    path('deconnexion/', views.deconnexion_view, name='deconnexion'),
    path('dashboard/', views.dashboard_redirect_view, name='dashboard'),
    
    # Admin Panel Routes
    path('admin-dashboard/', views.dashboard_admin, name='dashboard_admin'),
    path('admin-dashboard/utilisateurs/', views.admin_users, name='admin_users'),
    path('admin-dashboard/utilisateurs/ajouter/', views.admin_add_user, name='admin_add_user'),
    path('admin-dashboard/utilisateurs/<int:user_id>/', views.user_details, name='user_details'),
    path('admin-dashboard/utilisateurs/modifier/<int:user_id>/', views.admin_edit_user, name='admin_edit_user'),
    path('admin-dashboard/utilisateurs/toggle/<int:user_id>/', views.toggle_user_active, name='toggle_user_active'),
    path('admin-dashboard/matieres/', views.admin_matieres, name='admin_matieres'),
    path('admin-dashboard/matieres/ajouter/', views.admin_add_matiere, name='admin_add_matiere'),
    path('admin-dashboard/matieres/modifier/<int:matiere_id>/', views.admin_edit_matiere, name='admin_edit_matiere'),
    path('admin-dashboard/demandes/', views.admin_requests, name='admin_requests'),
    path('admin-dashboard/demandes/process/<int:req_id>/<str:status>/', views.process_document_request, name='process_document_request'),
    path('admin-dashboard/reclamations/process/<int:rec_id>/<str:status>/', views.process_reclamation, name='process_reclamation'),
    path('admin-dashboard/utilisateurs/supprimer/<int:user_id>/', views.supprimer_utilisateur, name='supprimer_utilisateur'),

    # Teacher Panel Routes
    path('teacher-dashboard/', views.dashboard_enseignant, name='dashboard_enseignant'),
    path('teacher-dashboard/etudiants/', views.teacher_students, name='teacher_students'),
    path('teacher-dashboard/notes/', views.teacher_notes, name='teacher_notes'),
    path('teacher-dashboard/notes/ajouter/', views.teacher_add_note, name='teacher_add_note'),
    path('teacher-dashboard/notes/modifier/<int:note_id>/', views.teacher_edit_note, name='teacher_edit_note'),
    path('teacher-dashboard/convocations/', views.teacher_convocations, name='teacher_convocations'),
    path('teacher-dashboard/supprimer-note/<int:note_id>/', views.supprimer_note, name='supprimer_note'),

    # Student Panel Routes
    path('student-dashboard/', views.dashboard_etudiant, name='dashboard_etudiant'),
    path('student-dashboard/notes/', views.student_notes, name='student_notes'),
    path('student-dashboard/notes/reclamer/<int:note_id>/', views.student_add_reclamation, name='student_add_reclamation'),
    path('student-dashboard/notes/reclamations/modifier/<int:rec_id>/', views.student_edit_reclamation, name='student_edit_reclamation'),
    path('student-dashboard/absences/', views.student_absences, name='student_absences'),
    path('student-dashboard/documents/', views.student_documents, name='student_documents'),
    path('student-dashboard/documents/modifier/<int:req_id>/', views.student_edit_document, name='student_edit_document'),
    path('student-dashboard/convocations/', views.student_convocations, name='student_convocations'),
    path('student-dashboard/convocations/read/<int:conv_id>/', views.read_convocation, name='read_convocation'),

    # Summon (Convocation) route
    path('convocation/creer/<int:recipient_id>/', views.creer_convocation, name='creer_convocation'),

    # Global search (DashStack top bar)
    path('recherche/', views.recherche, name='recherche'),

    # Chat Room Routes
    path('chat/', views.chat_index, name='chat_index'),
    path('chat/<int:recipient_id>/', views.chat_room, name='chat_room'),
    path('chat/api/messages/<int:recipient_id>/', views.chat_messages_api, name='chat_messages_api'),
]
