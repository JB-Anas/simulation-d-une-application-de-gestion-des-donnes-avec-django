import authentification
import admin
import etudiant
import enseignant
def main():
    while True:
        print("\n" + "="*20)
        print("  MENU PRINCIPAL  ")
        print("="*20)
        print("1. Connexion")
        print("2. Inscription")
        print("3. Quitter")

        choix = input("choisissez une option :")

        if choix == "1":
            email=input("Email : ")
            password=input("mot de passe: ")

            role,user_info=authentification.login(email,password)

            if role=="administrateurs":
                admin.menu_admin(user_info)
            elif role == "etudiants":
                etudiant.menu_etudiant(user_info)
            elif role == "enseignants":
                enseignant.menu_enseignant(user_info)

        elif choix == "2":
            authentification.inscription()

        elif choix =="3":
            print("Au revoir !")
            break

        else:
            print("Option invalide")

if __name__ == "__main__":
    main()    