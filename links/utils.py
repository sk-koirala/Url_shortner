import secrets, string
from django.contrib.auth.hashers import make_password, check_password

ALPHABET = string.ascii_letters + string.digits

def generate_code(length=7):
    return ''.join(secrets.choice(ALPHABET) for _ in range(length))

def unique_code(model, length=7):
    while True:
        code = generate_code(length)
        if not model.objects.filter(short_code=code).exists():
            return code

def hash_password(raw: str) -> str:
    return make_password(raw) if raw else ''

def verify_password(hashed: str, raw: str) -> bool:
    if not hashed:
        return True
    return check_password(raw, hashed)
