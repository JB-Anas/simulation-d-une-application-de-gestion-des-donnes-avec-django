import data

def menu_enseignant(user_info):
    while True:
        print(f"\n--- ESPACE ENSEIGNANT ---")
        print(f"Bienvenue, {user_info['nom']}")
        print("1. Saisir des notes")
        print("2. Afficher la liste des étudiants")
        print("3. Quitter")

        choix =input("action : ")

        if choix == "1":
            saisir_notes()
        elif choix == "2":
            print("afficher les etudiants")
            afficher_etudiant()
        elif choix == "3":
            break
        else :
            print("choix introuvable")

def afficher_etudiant():
    print("\n--- LISTE DES ÉTUDIANTS ---")
    for user_dict in data.etudiants:
        for uid,info in user_dict.items():
            print(f"ID: {uid} | Nom: {info['nom']} | Email: {info['email']}")

def saisir_notes():
    afficher_etudiant() 
    
    try:
        id_cible = int(input("\nEntrez l'ID de l'étudiant : "))
        note = float(input("Entrez la note : "))
    except ValueError:
        print("Erreur : Veuillez entrer un nombre valide.")
        return

    for user_dict in data.etudiants:
        if id_cible in user_dict: 
            
            if "notes" not in user_dict[id_cible]:
                user_dict[id_cible]["notes"] = []
            
            user_dict[id_cible]["notes"].append(note)
            
            data.sauvegarder() 
            print(f"Note {note} ajoutée avec succès.")
            return
            
    print("Étudiant introuvable.")