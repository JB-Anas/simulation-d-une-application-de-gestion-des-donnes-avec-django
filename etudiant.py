def menu_etudiant(user_info):
    while True:
        print(f"\n--- ESPACE ÉTUDIANT ---")
        print(f"Bienvenue, {user_info['nom']}")
        print("1. Voir mes notes")
        print("2. Quitter")

        choix = input("Action : ")
        
        if choix == "1":
            afficher_mes_notes(user_info)
        elif choix == "2":
            break

def afficher_mes_notes(user_info):
    if "notes" in user_info and user_info["notes"]:
        notes = user_info["notes"]
        print(f"\nVos notes : {notes}")
        
        moyenne = sum(notes) / len(notes)
        print(f"Moyenne actuelle : {moyenne:.2f}")
    else:
        print("\nVous n'avez pas encore de notes.")