from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.db.models import Q, Sum, F, Avg
from django.http import JsonResponse
from decimal import Decimal
import json

from gestion_scolaire.models import Matiere, Note, Absence, DemandeDocument, Reclamation, Convocation, ChatMessage
from gestion_scolaire.forms import (
    UtilisateurCreationForm, 
    UtilisateurEditionForm,
    MatiereCreationForm, 
    SaisirNoteForm, 
    DemandeDocumentForm, 
    ReclamationForm, 
    ConvocationForm
)

User = get_user_model()

# ==========================================
# 🔑 AUTHENTICATION & LOGIN
# ==========================================

def connexion_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
        
    if request.method == 'POST':
        identifier = request.POST.get('identifier', '').strip()
        password = request.POST.get('password', '').strip()
        
        # Allow login by email or username
        username = identifier
        if '@' in identifier:
            try:
                target_user = User.objects.get(email__iexact=identifier)
                username = target_user.username
            except User.DoesNotExist:
                pass

        # Check if user exists and is deactivated to return specific error message
        try:
            db_user = User.objects.get(username=username)
            if not db_user.is_active and db_user.check_password(password):
                messages.error(request, "Votre compte a été désactivé par l'administrateur.")
                return render(request, 'gestion_scolaire/login.html')
        except User.DoesNotExist:
            pass
                
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f"Connexion réussie. Bienvenue, {user.first_name} !")
            return redirect('dashboard')
        else:
            messages.error(request, "Identifiant ou mot de passe incorrect.")
            
    return render(request, 'gestion_scolaire/login.html')

def deconnexion_view(request):
    logout(request)
    messages.info(request, "Vous avez été déconnecté.")
    return redirect('connexion')

@login_required
def dashboard_redirect_view(request):
    if request.user.role == 'admin':
        return redirect('dashboard_admin')
    elif request.user.role == 'teacher':
        return redirect('dashboard_enseignant')
    else:
        return redirect('dashboard_etudiant')


# ==========================================
# 👑 ADMINISTRATOR VIEWS
# ==========================================

@login_required
def dashboard_admin(request):
    if request.user.role != 'admin':
        messages.error(request, "Accès interdit.")
        return redirect('dashboard')

    # Dashboard Overview only (Quick summary stats)
    stats = {
        'total_users': User.objects.count(),
        'admins': User.objects.filter(role='admin').count(),
        'teachers': User.objects.filter(role='teacher').count(),
        'students': User.objects.filter(role='student').count(),
        'matieres': Matiere.objects.count(),
        'absences_non_just': Absence.objects.filter(justifiee=False).count(),
        'demandes_attente': DemandeDocument.objects.filter(statut='en_attente').count(),
        'reclamations_attente': Reclamation.objects.filter(statut='en_attente').count(),
    }
    
    # Recent activities
    recent_users = User.objects.all().order_by('-date_joined')[:5]
    recent_notes = Note.objects.all().order_by('-date_saisie')[:5]

    context = {
        'stats': stats,
        'recent_users': recent_users,
        'recent_notes': recent_notes,
    }
    return render(request, 'gestion_scolaire/dashboard_admin.html', context)

@login_required
def admin_users(request):
    if request.user.role != 'admin':
        messages.error(request, "Accès interdit.")
        return redirect('dashboard')
        
    students = User.objects.filter(role='student').order_by('last_name')
    teachers = User.objects.filter(role='teacher').order_by('last_name')
    admins = User.objects.filter(role='admin').order_by('last_name')
    
    context = {
        'students': students,
        'teachers': teachers,
        'admins': admins,
    }
    return render(request, 'gestion_scolaire/admin_users.html', context)

@login_required
def admin_add_user(request):
    if request.user.role != 'admin':
        messages.error(request, "Accès interdit.")
        return redirect('dashboard')
        
    form = UtilisateurCreationForm()
    if request.method == 'POST':
        form = UtilisateurCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f"Utilisateur {user.get_full_name()} créé avec succès.")
            return redirect('admin_users')
            
    return render(request, 'gestion_scolaire/admin_add_user.html', {'form': form})

@login_required
def admin_edit_user(request, user_id):
    if request.user.role != 'admin':
        messages.error(request, "Accès interdit.")
        return redirect('dashboard')
        
    user_to_edit = get_object_or_404(User, id=user_id)
    form = UtilisateurEditionForm(instance=user_to_edit)
    if request.method == 'POST':
        form = UtilisateurEditionForm(request.POST, instance=user_to_edit)
        if form.is_valid():
            form.save()
            messages.success(request, f"Profil de {user_to_edit.get_full_name()} mis à jour.")
            return redirect('admin_users')
            
    return render(request, 'gestion_scolaire/admin_edit_user.html', {'form': form, 'user_to_edit': user_to_edit})

@login_required
def user_details(request, user_id):
    if request.user.role != 'admin':
        messages.error(request, "Accès interdit.")
        return redirect('dashboard')
        
    profile_user = get_object_or_404(User, id=user_id)
    context = {'profile_user': profile_user}
    
    if profile_user.role == 'student':
        notes = Note.objects.filter(etudiant=profile_user).select_related('matiere')
        absences = Absence.objects.filter(etudiant=profile_user).select_related('matiere')
        convocations = Convocation.objects.filter(recipient=profile_user).order_by('-date_sent')
        
        total_points = Decimal('0.00')
        total_coeffs = 0.0
        for n in notes:
            total_points += Decimal(str(n.note)) * Decimal(str(n.matiere.coefficient))
            total_coeffs += n.matiere.coefficient
        moyenne = total_points / Decimal(str(total_coeffs)) if total_coeffs > 0 else None
        
        context.update({
            'notes': notes,
            'absences': absences,
            'convocations': convocations,
            'moyenne': moyenne,
            'total_coeffs': total_coeffs,
        })
        
    elif profile_user.role == 'teacher':
        matieres = Matiere.objects.filter(enseignant=profile_user)
        notes_entered = Note.objects.filter(matiere__enseignant=profile_user).select_related('etudiant', 'matiere')
        convocations = Convocation.objects.filter(Q(sender=profile_user) | Q(recipient=profile_user)).order_by('-date_sent')
        
        context.update({
            'matieres': matieres,
            'notes_entered': notes_entered,
            'convocations': convocations,
        })
        
    return render(request, 'gestion_scolaire/user_details.html', context)

@login_required
def toggle_user_active(request, user_id):
    if request.user.role != 'admin':
        messages.error(request, "Accès interdit.")
        return redirect('dashboard')
        
    target_user = get_object_or_404(User, id=user_id)
    if target_user == request.user:
        messages.error(request, "Vous ne pouvez pas désactiver votre propre compte.")
    else:
        target_user.is_active = not target_user.is_active
        target_user.save()
        status = "activé" if target_user.is_active else "désactivé"
        messages.success(request, f"Le compte de {target_user.get_full_name()} a été {status}.")
        
    return redirect('admin_users')

@login_required
def supprimer_utilisateur(request, user_id):
    if request.user.role != 'admin':
        messages.error(request, "Accès interdit.")
        return redirect('dashboard')
        
    user_to_delete = get_object_or_404(User, id=user_id)
    if user_to_delete == request.user:
        messages.error(request, "Vous ne pouvez pas supprimer votre propre compte.")
    else:
        name = user_to_delete.get_full_name()
        user_to_delete.delete()
        messages.success(request, f"L'utilisateur {name} a été supprimé.")
        
    return redirect('admin_users')

@login_required
def admin_matieres(request):
    if request.user.role != 'admin':
        messages.error(request, "Accès interdit.")
        return redirect('dashboard')
        
    matieres = Matiere.objects.all().order_by('nom')
    return render(request, 'gestion_scolaire/admin_matieres.html', {'matieres': matieres})

@login_required
def admin_add_matiere(request):
    if request.user.role != 'admin':
        messages.error(request, "Accès interdit.")
        return redirect('dashboard')
        
    form = MatiereCreationForm()
    if request.method == 'POST':
        form = MatiereCreationForm(request.POST)
        if form.is_valid():
            matiere = form.save()
            messages.success(request, f"Matière '{matiere.nom}' créée et attribuée.")
            return redirect('admin_matieres')
            
    return render(request, 'gestion_scolaire/admin_add_matiere.html', {'form': form})

@login_required
def admin_edit_matiere(request, matiere_id):
    if request.user.role != 'admin':
        messages.error(request, "Accès interdit.")
        return redirect('dashboard')
        
    matiere = get_object_or_404(Matiere, id=matiere_id)
    form = MatiereCreationForm(instance=matiere)
    if request.method == 'POST':
        form = MatiereCreationForm(request.POST, instance=matiere)
        if form.is_valid():
            form.save()
            messages.success(request, f"Matière '{matiere.nom}' mise à jour.")
            return redirect('admin_matieres')
            
    return render(request, 'gestion_scolaire/admin_edit_matiere.html', {'form': form, 'matiere': matiere})

@login_required
def admin_requests(request):
    if request.user.role != 'admin':
        messages.error(request, "Accès interdit.")
        return redirect('dashboard')
        
    demandes = DemandeDocument.objects.all().select_related('etudiant').order_by('-date_demande')
    reclamations = Reclamation.objects.all().select_related('etudiant', 'note__matiere').order_by('-date_creation')
    
    context = {
        'demandes': demandes,
        'reclamations': reclamations,
    }
    return render(request, 'gestion_scolaire/admin_requests.html', context)

@login_required
def process_document_request(request, req_id, status):
    if request.user.role != 'admin':
        messages.error(request, "Accès interdit.")
        return redirect('dashboard')
        
    demande = get_object_or_404(DemandeDocument, id=req_id)
    if status in ['approuve', 'rejete']:
        demande.statut = status
        demande.save()
        messages.success(request, f"La demande de document a été mise à jour : {demande.get_statut_display()}.")
    return redirect('admin_requests')

@login_required
def process_reclamation(request, rec_id, status):
    if request.user.role != 'admin':
        messages.error(request, "Accès interdit.")
        return redirect('dashboard')
        
    reclamation = get_object_or_404(Reclamation, id=rec_id)
    if status in ['approuve', 'rejete']:
        reclamation.statut = status
        reclamation.save()
        messages.success(request, f"La réclamation de note a été mise à jour : {reclamation.get_statut_display()}.")
    return redirect('admin_requests')


# ==========================================
# 🏫 TEACHER VIEWS
# ==========================================

@login_required
def dashboard_enseignant(request):
    if request.user.role != 'teacher':
        messages.error(request, "Accès interdit.")
        return redirect('dashboard')
        
    matieres = Matiere.objects.filter(enseignant=request.user)
    stats = {
        'cours_count': matieres.count(),
        'total_notes': Note.objects.filter(matiere__enseignant=request.user).count(),
        'convocations_sent': Convocation.objects.filter(sender=request.user).count(),
    }
    
    recent_notes = Note.objects.filter(matiere__enseignant=request.user).order_by('-date_saisie')[:5]
    convocations = Convocation.objects.filter(sender=request.user).order_by('-date_sent')[:5]
    
    context = {
        'stats': stats,
        'matieres': matieres,
        'recent_notes': recent_notes,
        'convocations': convocations,
    }
    return render(request, 'gestion_scolaire/dashboard_enseignant.html', context)

@login_required
def teacher_students(request):
    if request.user.role != 'teacher':
        messages.error(request, "Accès interdit.")
        return redirect('dashboard')
        
    students = User.objects.filter(role='student').order_by('last_name')
    return render(request, 'gestion_scolaire/teacher_students.html', {'students': students})

@login_required
def teacher_notes(request):
    if request.user.role != 'teacher':
        messages.error(request, "Accès interdit.")
        return redirect('dashboard')
        
    notes = Note.objects.filter(matiere__enseignant=request.user).order_by('-date_saisie')
    return render(request, 'gestion_scolaire/teacher_notes.html', {'notes': notes})

@login_required
def teacher_add_note(request):
    if request.user.role != 'teacher':
        messages.error(request, "Accès interdit.")
        return redirect('dashboard')
        
    form = SaisirNoteForm(teacher=request.user)
    if request.method == 'POST':
        form = SaisirNoteForm(request.POST, teacher=request.user)
        if form.is_valid():
            note = form.save()
            messages.success(request, f"Note de {note.note} enregistrée pour {note.etudiant.get_full_name()} en '{note.matiere.nom}'.")
            return redirect('teacher_notes')
            
    return render(request, 'gestion_scolaire/teacher_add_note.html', {'form': form})

@login_required
def teacher_edit_note(request, note_id):
    if request.user.role != 'teacher':
        messages.error(request, "Accès interdit.")
        return redirect('dashboard')
        
    note = get_object_or_404(Note, id=note_id, matiere__enseignant=request.user)
    form = SaisirNoteForm(instance=note, teacher=request.user)
    if request.method == 'POST':
        form = SaisirNoteForm(request.POST, instance=note, teacher=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, f"Note de {note.note} en '{note.matiere.nom}' pour {note.etudiant.get_full_name()} mise à jour.")
            return redirect('teacher_notes')
            
    return render(request, 'gestion_scolaire/teacher_edit_note.html', {'form': form, 'note': note})

@login_required
def supprimer_note(request, note_id):
    if request.user.role != 'teacher':
        messages.error(request, "Accès interdit.")
        return redirect('dashboard')
        
    note = get_object_or_404(Note, id=note_id, matiere__enseignant=request.user)
    name = note.etudiant.get_full_name()
    val = note.note
    note.delete()
    messages.success(request, f"Note de {val} supprimée pour {name}.")
    return redirect('teacher_notes')

@login_required
def teacher_convocations(request):
    if request.user.role != 'teacher':
        messages.error(request, "Accès interdit.")
        return redirect('dashboard')
        
    convocations = Convocation.objects.filter(sender=request.user).order_by('-date_sent')
    return render(request, 'gestion_scolaire/teacher_convocations.html', {'convocations': convocations})


# ==========================================
# 🎓 STUDENT VIEWS
# ==========================================

@login_required
def dashboard_etudiant(request):
    if request.user.role != 'student':
        messages.error(request, "Accès interdit.")
        return redirect('dashboard')
        
    notes = Note.objects.filter(etudiant=request.user).select_related('matiere')
    absences = Absence.objects.filter(etudiant=request.user).select_related('matiere')
    convocations = Convocation.objects.filter(recipient=request.user, statut='en_attente')
    
    total_points = Decimal('0.00')
    total_coeffs = 0.0
    chart_labels = []
    chart_data = []

    for n in notes:
        total_points += Decimal(str(n.note)) * Decimal(str(n.matiere.coefficient))
        total_coeffs += n.matiere.coefficient
        chart_labels.append(n.matiere.nom)
        chart_data.append(float(n.note))

    moyenne = total_points / Decimal(str(total_coeffs)) if total_coeffs > 0 else None

    context = {
        'moyenne': moyenne,
        'total_coeffs': total_coeffs,
        'absences_count': absences.count(),
        'absences_non_just': absences.filter(justifiee=False).count(),
        'convocations_count': convocations.count(),
        'chart_labels': chart_labels,
        'chart_data': chart_data,
    }
    return render(request, 'gestion_scolaire/dashboard_etudiant.html', context)

@login_required
def student_notes(request):
    if request.user.role != 'student':
        messages.error(request, "Accès interdit.")
        return redirect('dashboard')
        
    notes = Note.objects.filter(etudiant=request.user).select_related('matiere', 'matiere__enseignant').order_by('matiere__nom')
    reclamations = Reclamation.objects.filter(etudiant=request.user).select_related('note')
    
    reclamated_note_ids = [r.note.id for r in reclamations]
    
    context = {
        'notes': notes,
        'reclamated_note_ids': reclamated_note_ids,
        'reclamations': reclamations,
    }
    return render(request, 'gestion_scolaire/student_notes.html', context)

@login_required
def student_add_reclamation(request, note_id):
    if request.user.role != 'student':
        messages.error(request, "Accès interdit.")
        return redirect('dashboard')
        
    note = get_object_or_404(Note, id=note_id, etudiant=request.user)
    
    if Reclamation.objects.filter(etudiant=request.user, note=note).exists():
        messages.warning(request, "Une réclamation a déjà été déposée pour cette note.")
        return redirect('student_notes')
        
    form = ReclamationForm()
    if request.method == 'POST':
        form = ReclamationForm(request.POST)
        if form.is_valid():
            recl = form.save(commit=False)
            recl.etudiant = request.user
            recl.note = note
            recl.save()
            messages.success(request, f"Réclamation déposée avec succès pour '{note.matiere.nom}'.")
            return redirect('student_notes')
            
    return render(request, 'gestion_scolaire/student_add_reclamation.html', {'form': form, 'note': note})

@login_required
def student_edit_reclamation(request, rec_id):
    if request.user.role != 'student':
        messages.error(request, "Accès interdit.")
        return redirect('dashboard')
        
    reclamation = get_object_or_404(Reclamation, id=rec_id, etudiant=request.user)
    if reclamation.statut != 'en_attente':
        messages.error(request, "Vous ne pouvez pas modifier une réclamation déjà traitée.")
        return redirect('student_notes')
        
    form = ReclamationForm(instance=reclamation)
    if request.method == 'POST':
        form = ReclamationForm(request.POST, instance=reclamation)
        if form.is_valid():
            form.save()
            messages.success(request, "Votre réclamation a été modifiée avec succès.")
            return redirect('student_notes')
            
    return render(request, 'gestion_scolaire/student_edit_reclamation.html', {'form': form, 'reclamation': reclamation})

@login_required
def student_absences(request):
    if request.user.role != 'student':
        messages.error(request, "Accès interdit.")
        return redirect('dashboard')
        
    absences = Absence.objects.filter(etudiant=request.user).select_related('matiere').order_by('-date_absence')
    return render(request, 'gestion_scolaire/student_absences.html', {'absences': absences})

@login_required
def student_documents(request):
    if request.user.role != 'student':
        messages.error(request, "Accès interdit.")
        return redirect('dashboard')
        
    demandes = DemandeDocument.objects.filter(etudiant=request.user).order_by('-date_demande')
    form = DemandeDocumentForm()
    
    if request.method == 'POST':
        form = DemandeDocumentForm(request.POST)
        if form.is_valid():
            dem = form.save(commit=False)
            dem.etudiant = request.user
            dem.save()
            messages.success(request, f"Demande de '{dem.get_type_document_display()}' envoyée à l'administration.")
            return redirect('student_documents')
            
    context = {
        'demandes': demandes,
        'form': form,
    }
    return render(request, 'gestion_scolaire/student_documents.html', context)

@login_required
def student_edit_document(request, req_id):
    if request.user.role != 'student':
        messages.error(request, "Accès interdit.")
        return redirect('dashboard')
        
    demande = get_object_or_404(DemandeDocument, id=req_id, etudiant=request.user)
    if demande.statut != 'en_attente':
        messages.error(request, "Vous ne pouvez pas modifier une demande déjà traitée.")
        return redirect('student_documents')
        
    form = DemandeDocumentForm(instance=demande)
    if request.method == 'POST':
        form = DemandeDocumentForm(request.POST, instance=demande)
        if form.is_valid():
            form.save()
            messages.success(request, "Votre demande de document a été modifiée.")
            return redirect('student_documents')
            
    return render(request, 'gestion_scolaire/student_edit_document.html', {'form': form, 'demande': demande})

@login_required
def student_convocations(request):
    if request.user.role != 'student':
        messages.error(request, "Accès interdit.")
        return redirect('dashboard')
        
    convocations = Convocation.objects.filter(recipient=request.user).order_by('-date_sent')
    return render(request, 'gestion_scolaire/student_convocations.html', {'convocations': convocations})

@login_required
def read_convocation(request, conv_id):
    conv = get_object_or_404(Convocation, id=conv_id, recipient=request.user)
    conv.statut = 'lu'
    conv.save()
    messages.info(request, "Convocation marquée comme lue.")
    return redirect('student_convocations')


# ==========================================
# ✉️ SUMMON / CONVOCATION CREATION VIEW
# ==========================================

@login_required
def creer_convocation(request, recipient_id):
    recipient = get_object_or_404(User, id=recipient_id)
    
    is_authorized = False
    if request.user.role == 'admin':
        is_authorized = True
    elif request.user.role == 'teacher' and recipient.role == 'student':
        is_authorized = True
        
    if not is_authorized:
        messages.error(request, "Vous n'êtes pas autorisé à convoquer cet utilisateur.")
        return redirect('dashboard')
        
    form = ConvocationForm()
    if request.method == 'POST':
        form = ConvocationForm(request.POST)
        if form.is_valid():
            conv = form.save(commit=False)
            conv.sender = request.user
            conv.recipient = recipient
            conv.save()
            messages.success(request, f"Convocation envoyée avec succès à {recipient.get_full_name()}.")
            
            if request.user.role == 'admin':
                return redirect('admin_users')
            else:
                return redirect('teacher_students')
                
    context = {
        'form': form,
        'recipient': recipient,
    }
    return render(request, 'gestion_scolaire/creer_convocation.html', context)


# ==========================================
# 💬 AJAX CHAT MESSENGER VIEWS
# ==========================================

@login_required
def chat_index(request):
    users = User.objects.exclude(id=request.user.id).order_by('role', 'last_name')
    return render(request, 'gestion_scolaire/chat_room.html', {'chat_users': users, 'active_recipient': None})

@login_required
def chat_room(request, recipient_id):
    recipient = get_object_or_404(User, id=recipient_id)
    users = User.objects.exclude(id=request.user.id).order_by('role', 'last_name')
    
    messages_query = ChatMessage.objects.filter(
        Q(sender=request.user, recipient=recipient) |
        Q(sender=recipient, recipient=request.user)
    ).order_by('timestamp')
    
    context = {
        'chat_users': users,
        'active_recipient': recipient,
        'chat_messages': messages_query,
    }
    return render(request, 'gestion_scolaire/chat_room.html', context)

@login_required
def chat_messages_api(request, recipient_id):
    recipient = get_object_or_404(User, id=recipient_id)
    
    if request.method == 'GET':
        messages_query = ChatMessage.objects.filter(
            Q(sender=request.user, recipient=recipient) |
            Q(sender=recipient, recipient=request.user)
        ).order_by('timestamp')
        
        data = [{
            'id': msg.id,
            'sender_id': msg.sender.id,
            'sender_name': msg.sender.get_full_name(),
            'message': msg.message,
            'timestamp': msg.timestamp.strftime('%d/%m/%Y %H:%M')
        } for msg in messages_query]
        return JsonResponse({'messages': data})
        
    elif request.method == 'POST':
        message_text = ''
        if request.content_type == 'application/json':
            try:
                body = json.loads(request.body)
                message_text = body.get('message', '').strip()
            except json.JSONDecodeError:
                pass
        else:
            message_text = request.POST.get('message', '').strip()
            
        if not message_text:
            return JsonResponse({'error': 'Le message ne peut pas être vide.'}, status=400)
            
        msg = ChatMessage.objects.create(
            sender=request.user,
            recipient=recipient,
            message=message_text
        )
        
        return JsonResponse({
            'success': True,
            'message': {
                'id': msg.id,
                'sender_id': msg.sender.id,
                'sender_name': msg.sender.get_full_name(),
                'message': msg.message,
                'timestamp': msg.timestamp.strftime('%d/%m/%Y %H:%M')
            }
        })

    return JsonResponse({'error': 'Méthode non autorisée.'}, status=405)


# ==========================================
# 🔍 GLOBAL SEARCH (barre de recherche DashStack)
# ==========================================

@login_required
def recherche(request):
    """Recherche globale, filtrée selon le rôle de l'utilisateur connecté."""
    query = request.GET.get('q', '').strip()
    context = {'query': query}

    if query:
        if request.user.role == 'admin':
            context['utilisateurs'] = User.objects.filter(
                Q(username__icontains=query) |
                Q(first_name__icontains=query) |
                Q(last_name__icontains=query) |
                Q(email__icontains=query)
            ).order_by('last_name')
            context['matieres'] = Matiere.objects.filter(nom__icontains=query)
        elif request.user.role == 'teacher':
            context['notes'] = Note.objects.filter(
                matiere__enseignant=request.user
            ).filter(
                Q(etudiant__first_name__icontains=query) |
                Q(etudiant__last_name__icontains=query) |
                Q(etudiant__username__icontains=query) |
                Q(matiere__nom__icontains=query)
            ).select_related('etudiant', 'matiere')
            context['etudiants'] = User.objects.filter(
                role='student',
                notes__matiere__enseignant=request.user
            ).filter(
                Q(first_name__icontains=query) |
                Q(last_name__icontains=query) |
                Q(username__icontains=query)
            ).distinct().order_by('last_name')
        else:  # student
            context['notes'] = Note.objects.filter(
                etudiant=request.user,
                matiere__nom__icontains=query
            ).select_related('matiere')
            context['absences'] = Absence.objects.filter(
                etudiant=request.user,
                matiere__nom__icontains=query
            ).select_related('matiere')

    return render(request, 'gestion_scolaire/search_results.html', context)
