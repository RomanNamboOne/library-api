from passlib.context import CryptContext

_hasher = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_secret(raw: str) -> str:
    return _hasher.hash(raw)


def check_secret(raw: str, hashed: str) -> bool:
    return _hasher.verify(raw, hashed)