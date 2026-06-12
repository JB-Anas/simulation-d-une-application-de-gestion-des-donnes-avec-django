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
    except ValueError:
        print("Erreur : L'ID doit être un nombre entier.")
        return

    target_student_dict = None
    for user_dict in data.etudiants:
        if id_cible in user_dict: 
            target_student_dict = user_dict[id_cible]
            break

    if not target_student_dict:
        print("Étudiant introuvable.")
        return

    cours = input("Entrez la matière/cours : ").strip()
    if not cours:
        print("Erreur : Le nom de la matière ne peut pas être vide.")
        return

    try:
        note = float(input("Entrez la note (0 - 20) : "))
        if note < 0.0 or note > 20.0:
            print("Erreur : La note doit être comprise entre 0.0 et 20.0.")
            return
            
        coeff = float(input("Entrez le coefficient (ex: 2.0) : "))
        if coeff <= 0.0:
            print("Erreur : Le coefficient doit être strictement supérieur à 0.")
            return
    except ValueError:
        print("Erreur : Veuillez entrer des valeurs numériques valides.")
        return

    # S'assurer que la liste des notes existe et est du bon type
    if "notes" not in target_student_dict or not isinstance(target_student_dict["notes"], list):
        target_student_dict["notes"] = []
    
    # Conversion gracieuse des anciennes notes (floats) vers le nouveau format
    cleaned_notes = []
    for n in target_student_dict["notes"]:
        if isinstance(n, (int, float)):
            cleaned_notes.append({"cours": "Général", "note": float(n), "coeff": 1.0})
        elif isinstance(n, dict) and "cours" in n and "note" in n and "coeff" in n:
            cleaned_notes.append(n)
            
    cleaned_notes.append({
        "cours": cours,
        "note": note,
        "coeff": coeff
    })
    
    target_student_dict["notes"] = cleaned_notes
    data.sauvegarder() 
    print(f"Note de {note} (coeff {coeff}) en '{cours}' ajoutée avec succès.")