import hashlib
import os

def hash_password(password):
    """Hash a password using SHA-256 with salt"""
    salt = os.urandom(16).hex()
    pwd_hash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode('utf-8'), 100000)
    return f"{salt}${pwd_hash.hex()}"

def verify_password(stored_hash, provided_password):
    """Verify a password against stored hash"""
    if '$' not in stored_hash:
        return stored_hash == provided_password
    
    salt, pwd_hash = stored_hash.split('$')
    provided_hash = hashlib.pbkdf2_hmac('sha256', provided_password.encode('utf-8'), salt.encode('utf-8'), 100000)
    return provided_hash.hex() == pwd_hash
