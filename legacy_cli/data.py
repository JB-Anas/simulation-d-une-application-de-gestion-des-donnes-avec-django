import json
import os

administrateurs = [
    {1: {"nom": "Admin1", "email": "admin@mail.com", "password": "56d1a9dd1cfb5990dbfe229735fd9bf1$d885963ab156bd8aa14befb4584ea50eaed88c1450e642ff07c186c3181e0eb1"}}
]
etudiants = [
    {2: {"nom": "Ali", "email": "ali@mail.com", "password": "e228162aac8ae8859f82f8661c100f4a$056d54ec61dab98bb257109a04b99df0b237b89def8a7fb24fc24b4ff60634f3", "notes": []}}
]
enseignants = [
    {3: {"nom": "Sara", "email": "sara@mail.com", "password": "eb1be3ae92ad68567c82ac84c8cbb2d1$5ae5c5e0f89de9d828c4c7f6e60f7398da5c3108e54e5822c1264ea0ae8445cd"}}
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
        try:
            with open("database.json","r") as f:
                data_import = json.load(f)
                administrateurs = [{int(k): v for k, v in item.items()} for item in data_import.get("administrateurs", [])]
                etudiants = [{int(k): v for k, v in item.items()} for item in data_import.get("etudiants", [])]
                enseignants = [{int(k): v for k, v in item.items()} for item in data_import.get("enseignants", [])]
        except (json.JSONDecodeError, ValueError) as e:
            print(f"Erreur de chargement du fichier de base de données : {e}")
            print("Utilisation des données par défaut.")