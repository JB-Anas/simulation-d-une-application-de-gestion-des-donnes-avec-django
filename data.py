import json
import os
import security

# Default hashed passwords
# Original passwords: admin->123, ali->abc, sara->xyz
administrateurs = [
    {1:{"nom":"Admin1", "email":"admin@mail.com","password":security.hash_password("123")}}
]
etudiants = [
    {2:{"nom":"Ali","email":"ali@mail.com","password":security.hash_password("abc")}}
]
enseignants = [
    {3:{"nom":"Sara","email":"sara@mail.com","password":security.hash_password("xyz")}}
]

def sauvegarder():
    base_de_donner={
        "administrateurs": administrateurs,
        "etudiants": etudiants,
        "enseignants": enseignants
    }
    with open("database.json","w")as f:
        json.dump(base_de_donner,f,indent=4)
        print("Données synchronisées sur le disque.")

def charger():
    global administrateurs,etudiants,enseignants

    if os.path.exists("database.json"):
        with open("database.json","r") as f:
            data_import = json.load(f)
            administrateurs=data_import.get("administrateurs",[])
            etudiants=data_import.get("etudiants",[])
            enseignants=data_import.get("enseignants",[])

# Initialize database on import
charger()