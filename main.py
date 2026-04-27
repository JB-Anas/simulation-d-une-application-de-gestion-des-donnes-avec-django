import authentification
import admin
import etudiant
import enseignant
import data 

def main():
    data.charger() 
    tentative = 0 

    while True:
        print("\n" + "="*20)
        print("  MENU PRINCIPAL  ")
        print("="*20)
        print("1. Connexion")
        print("2. Inscription")
        print("3. Quitter")

        choix = input("choisissez une option : ")

        if choix == "1":
            email = input("Email: ")
            password = input("Mot de passe: ")
            role, user_info = authentification.login(email, password)

            if role: 
                tentative = 0 
                if role == "administrateurs": 
                    admin.menu_admin(user_info)
                elif role == "etudiants":
                    etudiant.menu_etudiant(user_info)
                elif role == "enseignants":
                    enseignant.menu_enseignant(user_info)
            else:
                tentative += 1
                print(f"Échec. Tentatives restantes : {3 - tentative}")
                if tentative == 3:
                    print("Accès refusé : 3 échecs consécutifs.")
                    break 

        elif choix == "2":
            authentification.inscription()
            data.sauvegarder() 

        elif choix == "3":
            data.sauvegarder()
            print("Au revoir !")
            break

        else:
            print("Option invalide")

if __name__ == "__main__":
    main()