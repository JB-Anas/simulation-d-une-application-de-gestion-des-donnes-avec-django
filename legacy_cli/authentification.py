import data
import security
import re

def validate_email(email):
    """Basic email validation"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password):
    """Validate password strength (minimum 8 characters, requiring at least one digit, one uppercase letter, and one lowercase letter)"""
    if len(password) < 8:
        print("Erreur: Le mot de passe doit avoir au moins 8 caractères.")
        return False
    if not any(c.isupper() for c in password):
        print("Erreur: Le mot de passe doit contenir au moins une lettre majuscule.")
        return False
    if not any(c.islower() for c in password):
        print("Erreur: Le mot de passe doit contenir au moins une lettre minuscule.")
        return False
    if not any(c.isdigit() for c in password):
        print("Erreur: Le mot de passe doit contenir au moins un chiffre.")
        return False
    return True

def inscription(is_admin_flow=False):
    if is_admin_flow:
        print("\n--- CRÉATION COMPTE PAR L'ADMINISTRATEUR ---")
        print("1. Administrateur | 2. Étudiant | 3. Enseignant")
        choix = input("Votre rôle : ")
    else:
        print("\n--- INSCRIPTION ÉTUDIANT ---")
        choix = "2"

    nom = input("Nom : ").strip()
    if not nom or len(nom) < 2:
        print("Erreur: Le nom doit avoir au moins 2 caractères.")
        return
    
    email = input("Email : ").strip()
    if not validate_email(email):
        print("Erreur: Format email invalide.")
        return
    
    # Vérification d'unicité de l'email
    tous_utilisateurs = data.administrateurs + data.etudiants + data.enseignants
    for user_dict in tous_utilisateurs:
        for uid, info in user_dict.items():
            if info['email'].lower() == email.lower():
                print("Erreur: Cet email est déjà utilisé par un autre compte.")
                return
    
    password = input("Mot de passe : ")
    if not validate_password(password):
        return
    
    # Calcul dynamique de l'ID pour éviter les collisions
    ids = []
    for user_list in [data.administrateurs, data.etudiants, data.enseignants]:
        for user_dict in user_list:
            for uid in user_dict.keys():
                ids.append(int(uid))
    new_id = max(ids) + 1 if ids else 1
    
    hashed_pwd = security.hash_password(password)
    
    if choix == "1":
        new_user = {new_id: {"nom": nom, "email": email, "password": hashed_pwd}}
        data.administrateurs.append(new_user)  
        print(f"Administrateur {nom} ajouté avec succès (ID: {new_id}).")
    elif choix == "2":
        new_user = {new_id: {"nom": nom, "email": email, "password": hashed_pwd, "notes": []}}
        data.etudiants.append(new_user)
        print(f"Inscription réussie (ID: {new_id}).")
    elif choix == "3":
        new_user = {new_id: {"nom": nom, "email": email, "password": hashed_pwd}}
        data.enseignants.append(new_user)
        print(f"Enseignant {nom} ajouté avec succès (ID: {new_id}).")
    else:
        print("Rôle invalide.") 

def login(email, password):
    roles = {
        "administrateurs": data.administrateurs,
        "etudiants": data.etudiants,
        "enseignants": data.enseignants
    }

    for nom_role, liste in roles.items():
        for user_dict in liste:
            for uid, info in user_dict.items():
                if info['email'] == email and security.verify_password(info['password'], password):
                    print(f"Connexion réussie. Bienvenue {info['nom']} !")
                    # Scrub password hash from returned info dictionary
                    session_info = {
                        "id": uid,
                        "nom": info["nom"],
                        "email": info["email"]
                    }
                    if "notes" in info:
                        session_info["notes"] = info["notes"]
                    return nom_role, session_info
                    
    print("Email ou mot de passe incorrect.")
    return None, None