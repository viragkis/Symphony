from pwdlib import PasswordHash

#argon2? --ajanlott
_pwd_hash = PasswordHash.recommended()


def hash_pwd(jelszo : str)-> str:
    return _pwd_hash.hash(jelszo)

def verify_pwd(jelszo : str, jelszo_hash : str) -> bool:
    return _pwd_hash.verify(jelszo, jelszo_hash)

#ellenorzeshez: python -c "from app.security import hash_pwd, verify_pwd as v; h = hash_pwd('titkos123'); print(h[:15], v('titkos123', h), v('rossz', h))"
#kimener: argon2id$v=19$ True False
