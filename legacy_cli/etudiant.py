import data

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
    student_id = user_info.get("id")
    student_data = None
    
    # Charger les données fraîches pour afficher les notes les plus récentes
    for user_dict in data.etudiants:
        if student_id in user_dict:
            student_data = user_dict[student_id]
            break
            
    if not student_data:
        student_data = user_info # Fallback

    if "notes" in student_data and student_data["notes"]:
        notes = student_data["notes"]
        
        print("\n" + "="*50)
        print(f"          RELEVÉ DE NOTES : {student_data['nom'].upper()}")
        print("="*50)
        print(f"{'Matière / Cours':<22} | {'Note':<8} | {'Coefficient':<12}")
        print("-"*50)
        
        somme_notes_coeffs = 0.0
        somme_coeffs = 0.0
        
        for item in notes:
            if isinstance(item, (int, float)):
                cours = "Général"
                note_val = float(item)
                coeff_val = 1.0
            elif isinstance(item, dict):
                cours = item.get("cours", "Inconnu")
                note_val = float(item.get("note", 0.0))
                coeff_val = float(item.get("coeff", 1.0))
            else:
                continue
                
            print(f"{cours:<22} | {note_val:<8.2f} | {coeff_val:<12.1f}")
            somme_notes_coeffs += note_val * coeff_val
            somme_coeffs += coeff_val
            
        print("-"*50)
        if somme_coeffs > 0:
            moyenne = somme_notes_coeffs / somme_coeffs
            print(f"{'MOYENNE PONDÉRÉE':<22} | {moyenne:<8.2f} | Coeffs: {somme_coeffs:<12.1f}")
        else:
            print("Erreur : Somme des coefficients nulle.")
        print("="*50)
    else:
        print("\nVous n'avez pas encore de notes.")