import data

def connexion(email,password):
    for user_dict in data.administrateur:
        for user_id ,info in user_dict.items():
            if info["email"]==email and info["password"] == password:
                 return "administrateur", info
    
    for user_dict in data.etudiant:
        for user_id, info in user_dict:
            if info["email"]==email and info["password"]==password:
                return "etudiant", info
    
    for user_dict in data.enseignants:
        for user_id , info in user_dict:
            if info["email"]==email and info["password"]==password:
                return "enseignants",info
    
    return None,None 