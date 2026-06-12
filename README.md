# Plateforme EMSI - Simulation de Gestion Scolaire (Version Django)

Bienvenue sur la **Plateforme EMSI**, une application web moderne de simulation de gestion scolaire développée en Django (v6.0.5) et SQLite. Cette application remplace l'ancienne version CLI basée sur des fichiers plats et introduit une architecture MVC complète, une interface utilisateur web soignée, ainsi que des workflows académiques et administratifs avancés.

---

## 📱 Aperçu de l'Application

La plateforme s'articule autour de trois profils d'utilisateurs distincts (**Administrateur**, **Enseignant**, **Étudiant**) disposant chacun de permissions et de fonctionnalités adaptées. L'interface est conçue pour ressembler au portail de l'EMSI, avec un design moderne, fluide et adaptatif (Vanilla CSS).

---

## 🛠️ Fonctionnalités Principales

### 1. Contrôle des Utilisateurs (Administrateur)
*   **Activation/Désactivation en un Clic** : Un commutateur (toggle switch) permet à l'administrateur de suspendre ou d'activer instantanément la connexion de n'importe quel compte.
*   **Blocage d'Authentification** : Les utilisateurs désactivés sont immédiatement bloqués lors de la tentative de connexion avec un message d'erreur explicatif : *"Votre compte a été désactivé par l'administrateur."*
*   **Fiches Profils Détaillées** :
    *   **Étudiants** : Détails, date d'inscription, calcul automatique de la moyenne générale pondérée, total des coefficients, relevé de notes complet, historique des absences et registre des convocations.
    *   **Enseignants** : Liste de ses matières enseignées et historique complet des notes qu'il a saisies.

### 2. Organisation Modulaire (Séparation des Sections)
*   Les tableaux de bord d'accueil sont épurés et réservés aux synthèses statistiques globales (Overview).
*   Chaque ensemble de données (utilisateurs, matières, demandes, notes, absences, documents) possède sa propre section isolée, accessible via la barre de navigation.

### 3. Gestion des Notes Restreinte (Enseignant)
*   **Permissions strictes** : Un enseignant peut saisir et modifier des notes **uniquement** pour les matières qui lui sont attribuées.
*   Le formulaire de saisie filtre automatiquement les matières disponibles pour restreindre le choix à celles de l'enseignant connecté.

### 4. Workflows Académiques et Administratifs (Étudiant)
*   **Suivi des Absences** : Visualisation claire du registre d'absences de l'étudiant avec cours, date et statut de justification.
*   **Demandes de Documents** : Permet aux étudiants de soumettre des demandes administratives (*Certificat de scolarité*, *Relevé de notes*, *Attestation de réussite*). L'administration peut approuver ou rejeter les demandes depuis sa section de gestion.
*   **Réclamations de Notes** : Les étudiants peuvent contester une note reçue en expliquant le motif. L'administration traite ensuite ces réclamations.
*   **Modifiabilité sous condition** : Un étudiant peut éditer ses demandes de documents et ses réclamations **uniquement** tant qu'elles sont dans l'état *En attente*.

### 5. Système de Convocation ("Come to Desk")
*   Permet aux rôles d'autorité de convoquer un autre utilisateur à leur bureau :
    *   L'**Administrateur** peut convoquer des Enseignants et des Étudiants.
    *   L'**Enseignant** peut convoquer des Étudiants.
*   Les étudiants reçoivent une notification visuelle en haut de leur dashboard et peuvent marquer la convocation comme "lue" après s'être présentés.

### 6. Messagerie Instantanée AJAX (Chat)
*   Un système de messagerie privée intégré permet à tous les utilisateurs d'échanger en temps réel.
*   La communication repose sur des requêtes AJAX asynchrones (polling à intervalle de 3 secondes) pour envoyer et recevoir des messages instantanément sans rechargement de page, éliminant le besoin de serveurs WebSocket/Redis externes complexes.

### 7. Édition Intégrale des Données (CRUD)
*   L'ensemble des entrées des dashboards est éditable grâce à des formulaires sécurisés (CSRF) :
    *   L'administrateur peut modifier les utilisateurs et les matières.
    *   L'enseignant peut modifier ses notes saisies.
    *   L'étudiant peut modifier ses demandes et réclamations en attente.

---

## 🗄️ Architecture des Modèles de Données (Base de Données)

Le schéma relationnel repose sur 8 tables SQLite :

```mermaid
erDiagram
    USER {
        int id PK
        string username
        string email
        string first_name
        string last_name
        string role "admin|teacher|student"
        boolean is_active
    }
    MATIERE {
        int id PK
        string nom
        float coefficient
        int enseignant_id FK
    }
    NOTE {
        int id PK
        int etudiant_id FK
        int matiere_id FK
        decimal note
        datetime date_saisie
    }
    ABSENCE {
        int id PK
        int etudiant_id FK
        int matiere_id FK
        date date_absence
        boolean justifiee
        string motif
    }
    DEMANDE_DOCUMENT {
        int id PK
        int etudiant_id FK
        string type_document
        string statut "en_attente|approuve|rejete"
        datetime date_demande
    }
    RECLAMATION {
        int id PK
        int etudiant_id FK
        int note_id FK
        string message
        string statut "en_attente|approuve|rejete"
        datetime date_creation
    }
    CONVOCATION {
        int id PK
        int sender_id FK
        int recipient_id FK
        string message
        string statut "en_attente|lu|archive"
        datetime date_sent
    }
    CHAT_MESSAGE {
        int id PK
        int sender_id FK
        int recipient_id FK
        string message
        datetime timestamp
    }

    USER ||--o{ MATIERE : "enseigne"
    USER ||--o{ NOTE : "reçoit"
    USER ||--o{ ABSENCE : "manque"
    USER ||--o{ DEMANDE_DOCUMENT : "demande"
    USER ||--o{ RECLAMATION : "soumet"
    USER ||--o{ CONVOCATION : "envoie/reçoit"
    USER ||--o{ CHAT_MESSAGE : "envoie/reçoit"
    MATIERE ||--o{ NOTE : "évalue"
    MATIERE ||--o{ ABSENCE : "concerne"
    NOTE ||--o{ RECLAMATION : "concerne"
```

---

## 🔑 Identifiants de Test (Générés par Seeding)

Pour vous connecter rapidement et tester les différents rôles sur la plateforme locale, les comptes suivants ont été pré-configurés dans la base de données :

| Profil | Identifiant (Username/Email) | Mot de passe | Rôle |
| :--- | :--- | :--- | :--- |
| **Administrateur** | `admin` / `admin@emsi.ma` | `admin123` | Gestion globale, approbation des requêtes, convocations |
| **Enseignant** | `prof_amrani` / `amrani@emsi.ma` | `prof123` | Saisie et modification de notes, convocation d'élèves |
| **Enseignant** | `prof_alaoui` / `alaoui@emsi.ma` | `prof123` | Saisie et modification de notes, convocation d'élèves |
| **Étudiant** | `etudiant_naji` / `naji@emsi.ma` | `student123` | Consultation, réclamations, demandes de documents |
| **Étudiant** | `etudiant_tazi` / `tazi@emsi.ma` | `student123` | Consultation, réclamations, demandes de documents |

---

## 🚀 Guide de Démarrage Rapide

### 1. Prérequis
Assurez-vous d'avoir Python 3.8+ installé sur votre machine.

### 2. Lancement du Serveur de Développement
Dans le répertoire racine du projet, lancez la commande suivante :
```bash
python manage.py runserver
```
Une fois démarré, le serveur est accessible à l'adresse : **[http://127.0.0.1:8000/](http://127.0.0.1:8000/)**

### 3. Initialiser ou Réinitialiser la Base de Données (Optionnel)
Si vous souhaitez réinitialiser ou recréer complètement la base de données avec les données de simulation par défaut :
```bash
# Supprimer la base existante si nécessaire
rm db.sqlite3

# Appliquer les migrations de structure
python manage.py migrate

# Insérer le jeu de données de test (seed)
python manage.py seed_db
```

### 4. Lancer la Suite de Tests Unitaires
Pour valider l'intégrité fonctionnelle et les règles de sécurité/redirection de l'application :
```bash
python manage.py test
```
La suite contient **15 tests unitaires** complets validant :
*   Les restrictions de rôles et de sécurité.
*   Le blocage des utilisateurs désactivés.
*   Les règles d'édition de notes par enseignant.
*   Les validations d'édition des demandes de documents et de réclamations de notes par l'étudiant.
