import data
import authentification

def menu_admin(user_info):
    while True: 
        print(f"\n--- ESPACE ADMINISTRATEUR ---")
        print(f"Utilisateur connecté : {user_info['nom']}")
        print("1. Ajouter un utilisateur")
        print("2. Supprimer un utilisateur")
        print("3. Afficher tous les utilisateurs")
        print("4. Quitter le menu")

        choix = input("action : ")
        if choix == "1":
            authentification.inscription(is_admin_flow=True)
            data.sauvegarder() 
        elif choix == "2":
            suprimer_utilisateur()
        elif choix == "3":
            afficher_utilisateur()
        elif choix == "4":
            break
        else:
            print("choix introuvable")

def suprimer_utilisateur():
    try:
        target_Id = int(input("Entrer l ID a suprimer: ")) 
    except ValueError:
        print("Erreur : L'ID doit être un nombre.")
        return

    toute_les_liste = [data.etudiants, data.administrateurs, data.enseignants]
    
    for liste in toute_les_liste:
        for user_dict in liste:
            if target_Id in user_dict:
                liste.remove(user_dict)
                data.sauvegarder() 
                print(f"L'utilisateur avec l'ID {target_Id} a été supprimé.")
                return
            
    print("ID introuvable")

def afficher_utilisateur():
    listes = [("Administrateurs", data.administrateurs), 
              ("Étudiants", data.etudiants), 
              ("Enseignants", data.enseignants)]
              
    for nom_role, l in listes:
        print(f"\n--- {nom_role} ---")
        for user_dict in l:
            for uid, info in user_dict.items(): 
                print(f"ID: {uid}  |  Nom: {info['nom']}  |  Email: {info['email']}")