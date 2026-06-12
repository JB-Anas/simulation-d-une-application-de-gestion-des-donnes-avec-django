import authentification
import admin
import etudiant
import enseignant
import data 
import getpass
import os
import time

# Activation des couleurs ANSI sur Windows
if os.name == 'nt':
    os.system('')

# Définition des codes de couleurs ANSI
BLUE = "\033[94m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
BOLD = "\033[1m"
RESET = "\033[0m"

# Dictionnaire de lockout en mémoire (email -> [tentatives, timestamp_lock])
lockout_db = {}

def check_lockout(email):
    """Vérifie si un email est bloqué temporairement"""
    if email in lockout_db:
        attempts, lock_time = lockout_db[email]
        if attempts >= 3:
            remaining = 30 - int(time.time() - lock_time)
            if remaining > 0:
                return remaining
            else:
                # Lockout expiré
                del lockout_db[email]
    return 0

def increment_failed_login(email):
    """Enregistre un échec de connexion pour l'email donné"""
    if email not in lockout_db:
        lockout_db[email] = [1, 0.0]
    else:
        lockout_db[email][0] += 1
        if lockout_db[email][0] >= 3:
            lockout_db[email][1] = time.time()

def reset_failed_login(email):
    """Réinitialise le compteur d'échecs après une connexion réussie"""
    if email in lockout_db:
        del lockout_db[email]

def main():
    data.charger() 

    while True:
        print("\n" + BLUE + "="*40 + RESET)
        print(BOLD + BLUE + "        SIMULATION DE GESTION SCOLAIRE" + RESET)
        print(BLUE + "="*40 + RESET)
        print(f"1. {BOLD}Connexion{RESET}")
        print(f"2. {BOLD}Inscription (Étudiant){RESET}")
        print(f"3. {BOLD}Quitter{RESET}")
        print(BLUE + "="*40 + RESET)

        choix = input("Choisissez une option : ").strip()

        if choix == "1":
            email = input("Email : ").strip()
            
            # Vérifier si l'adresse est bloquée
            lock_remaining = check_lockout(email)
            if lock_remaining > 0:
                print(RED + f"Erreur : Ce compte est bloqué en raison de trop nombreuses tentatives. Réessayez dans {lock_remaining} secondes." + RESET)
                continue
                
            password = getpass.getpass("Mot de passe : ")
            role, user_info = authentification.login(email, password)

            if role: 
                reset_failed_login(email)
                if role == "administrateurs": 
                    admin.menu_admin(user_info)
                elif role == "etudiants":
                    etudiant.menu_etudiant(user_info)
                elif role == "enseignants":
                    enseignant.menu_enseignant(user_info)
            else:
                increment_failed_login(email)
                lock_remaining = check_lockout(email)
                if lock_remaining > 0:
                    print(RED + f"Compte bloqué temporairement pour 30 secondes (3 échecs consécutifs)." + RESET)
                else:
                    attempts = lockout_db.get(email, [0])[0]
                    print(RED + f"Échec. Tentatives échouées : {attempts}/3" + RESET)

        elif choix == "2":
            authentification.inscription(is_admin_flow=False)
            data.sauvegarder() 

        elif choix == "3":
            data.sauvegarder()
            print(GREEN + "Données synchronisées. Au revoir !" + RESET)
            break

        else:
            print(YELLOW + "Option invalide" + RESET)

if __name__ == "__main__":
    main()