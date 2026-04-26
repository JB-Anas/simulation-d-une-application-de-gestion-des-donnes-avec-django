import data


def inscription():

    print("1. Administrateur | 2. Étudiant | 3. Enseignant")
    choix = input("Votre rôle : ")

    nom = input("nom: ")
    email = input("email :")
    password = input("mot de passe: ")
    new_id =len(data.administrateurs)+len(data.etudiants)+len(data.enseignants)+1
    new_user = {new_id: {"nom": nom, "email": email, "password": password}}

    if choix == "1":
        data.administrateurs.append(new_user)  
        print(f"Administrateur {nom} ajouter avec succes") 
    elif choix =="2":
        data.etudiants.append(new_user)
        print("Inscription reussie")
    elif choix == "3":
        data.enseignants.append(new_user)
        print(f"Enseignants {nom} ajouter avec succes") 

def login():
    email = input("Email : ")
    password = input("Mot de passe : ")

    roles = {
        "administrateurs": data.administrateurs,
        "etudiants": data.etudiants,
        "enseignants": data.enseignants
    }

    for nom_role, liste in roles.items():
        for user_dict in liste:
            for uid, info in user_dict.items():
                if info['email'] == email and info['password'] == password:
                    print(f"Connexion réussie. Bienvenue {info['nom']} !")
                    return nom_role, info
                    
    print("Email ou mot de passe incorrect.")
    return None, None