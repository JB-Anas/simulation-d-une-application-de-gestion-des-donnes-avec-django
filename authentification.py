import data
import security
import re

def validate_email(email):
    """Basic email validation"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password):
    """Validate password strength (minimum 3 characters for demo)"""
    if len(password) < 3:
        print("Erreur: Le mot de passe doit avoir au moins 3 caractères.")
        return False
    return True

def inscription():

    print("1. Administrateur | 2. Étudiant | 3. Enseignant")
    choix = input("Votre rôle : ")

    nom = input("nom: ").strip()
    if not nom or len(nom) < 2:
        print("Erreur: Le nom doit avoir au moins 2 caractères.")
        return
    
    email = input("email :").strip()
    if not validate_email(email):
        print("Erreur: Format email invalide.")
        return
    
    password = input("mot de passe: ")
    if not validate_password(password):
        return
    
    new_id =len(data.administrateurs)+len(data.etudiants)+len(data.enseignants)+1
    hashed_pwd = security.hash_password(password)
    new_user = {new_id: {"nom": nom, "email": email, "password": hashed_pwd}}

    if choix == "1":
        data.administrateurs.append(new_user)  
        print(f"Administrateur {nom} ajouter avec succes")
        data.sauvegarder()
    elif choix =="2":
        data.etudiants.append(new_user)
        print("Inscription reussie")
        data.sauvegarder()
    elif choix == "3":
        data.enseignants.append(new_user)
        print(f"Enseignants {nom} ajouter avec succes")
        data.sauvegarder()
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
                    return nom_role, info
                    
    print("Email ou mot de passe incorrect.")
    return None, None