from pwdlib import PasswordHash

#argon2? --ajanlott
_pwd_hash = PasswordHash.recommended()


def hash_pwd(jelszo : str)-> str:
    return _pwd_hash.hash(jelszo)

def verify_pwd(jelszo : str, jelszo_hash : str) -> bool:
    return _pwd_hash.verify(jelszo, jelszo_hash)