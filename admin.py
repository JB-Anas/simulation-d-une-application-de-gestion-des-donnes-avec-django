def menu_admin(user_info):
    print(f"\n--- ESPACE ADMINISTRATEUR ---")
    print(f"Utilisateur connecté : {user_info['nom']}")
    print("1. Ajouter un utilisateur")
    print("2. Supprimer un utilisateur")
    print("3. Quitter le menu")

    choix = input("action : ")
    if choix == "3":
        return