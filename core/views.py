from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Avg, Count

from .models import Utilisateur, Note
from .forms import LoginForm, UtilisateurForm, NoteForm


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    form = LoginForm()
    attempts = request.session.get('login_attempts', 0)

    if attempts >= 3:
        messages.error(request, 'Trop de tentatives. Rafraîchissez la page pour réessayer.')
        request.session['login_attempts'] = 0
        return render(request, 'core/login.html', {'form': form, 'locked': True})

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            user = authenticate(request, email=email, password=password)
            if user and user.is_active:
                login(request, user)
                request.session['login_attempts'] = 0
                return redirect('dashboard')
            else:
                attempts += 1
                request.session['login_attempts'] = attempts
                remaining = 3 - attempts
                if remaining > 0:
                    messages.error(request, f'Email ou mot de passe incorrect. {remaining} tentative(s) restante(s).')
                else:
                    messages.error(request, 'Compte bloqué temporairement. Rafraîchissez la page.')

    return render(request, 'core/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.success(request, 'Vous avez été déconnecté.')
    return redirect('login')


@login_required
def dashboard(request):
    role = request.user.role
    if role == 'administrateur':
        return redirect('admin_dashboard')
    elif role == 'etudiant':
        return redirect('student_dashboard')
    elif role == 'enseignant':
        return redirect('teacher_dashboard')
    return redirect('login')


# ─── Admin views ──────────────────────────────────────────────────────────────

@login_required
def admin_dashboard(request):
    if not request.user.is_admin:
        return redirect('dashboard')

    context = {
        'total_users': Utilisateur.objects.filter(is_active=True).count(),
        'total_etudiants': Utilisateur.objects.filter(role='etudiant', is_active=True).count(),
        'total_enseignants': Utilisateur.objects.filter(role='enseignant', is_active=True).count(),
        'total_admins': Utilisateur.objects.filter(role='administrateur', is_active=True).count(),
        'total_notes': Note.objects.count(),
        'recent_users': Utilisateur.objects.filter(is_active=True).order_by('-date_creation')[:6],
    }
    return render(request, 'core/admin_dashboard.html', context)


@login_required
def admin_users(request):
    if not request.user.is_admin:
        return redirect('dashboard')

    role_filter = request.GET.get('role', '')
    users = Utilisateur.objects.filter(is_active=True)
    if role_filter:
        users = users.filter(role=role_filter)
    users = users.order_by('role', 'nom')

    form = UtilisateurForm()
    if request.method == 'POST':
        form = UtilisateurForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, f'Utilisateur « {form.cleaned_data["nom"]} » ajouté avec succès.')
            return redirect('admin_users')

    context = {
        'users': users,
        'form': form,
        'role_filter': role_filter,
        'roles': Utilisateur.ROLES,
    }
    return render(request, 'core/admin_users.html', context)


@login_required
def delete_user(request, user_id):
    if not request.user.is_admin:
        return redirect('dashboard')

    user = get_object_or_404(Utilisateur, id=user_id)
    if user == request.user:
        messages.error(request, 'Vous ne pouvez pas supprimer votre propre compte.')
    else:
        nom = user.nom
        user.is_active = False
        user.save()
        messages.success(request, f'Utilisateur « {nom} » supprimé avec succès.')

    return redirect('admin_users')


# ─── Student views ─────────────────────────────────────────────────────────────

@login_required
def student_dashboard(request):
    if not request.user.is_etudiant:
        return redirect('dashboard')

    notes = Note.objects.filter(etudiant=request.user).select_related('ajoute_par')
    stats = notes.aggregate(moyenne=Avg('valeur'))
    moyenne = round(stats['moyenne'] or 0, 2)

    context = {
        'notes': notes,
        'moyenne': moyenne,
        'total_notes': notes.count(),
        'mention': _mention(moyenne) if notes.exists() else None,
    }
    return render(request, 'core/student_dashboard.html', context)


def _mention(moyenne):
    if moyenne >= 16:
        return ('Très Bien', 'success')
    elif moyenne >= 14:
        return ('Bien', 'info')
    elif moyenne >= 12:
        return ('Assez Bien', 'warning')
    elif moyenne >= 10:
        return ('Passable', 'passable')
    else:
        return ('Insuffisant', 'danger')


# ─── Teacher views ─────────────────────────────────────────────────────────────

@login_required
def teacher_dashboard(request):
    if not request.user.is_enseignant:
        return redirect('dashboard')

    etudiants = (
        Utilisateur.objects
        .filter(role='etudiant', is_active=True)
        .annotate(nb_notes=Count('notes'), moyenne=Avg('notes__valeur'))
        .order_by('nom')
    )

    form = NoteForm()
    if request.method == 'POST':
        form = NoteForm(request.POST)
        if form.is_valid():
            note = form.save(commit=False)
            note.ajoute_par = request.user
            note.save()
            etudiant_nom = note.etudiant.nom
            messages.success(request, f'Note {note.valeur}/20 ajoutée pour {etudiant_nom} en {note.matiere}.')
            return redirect('teacher_dashboard')

    notes_recentes = (
        Note.objects
        .filter(ajoute_par=request.user)
        .select_related('etudiant')
        .order_by('-date_ajout')[:10]
    )

    context = {
        'etudiants': etudiants,
        'form': form,
        'notes_recentes': notes_recentes,
        'total_etudiants': etudiants.count(),
        'total_notes_ajoutees': Note.objects.filter(ajoute_par=request.user).count(),
    }
    return render(request, 'core/teacher_dashboard.html', context)
