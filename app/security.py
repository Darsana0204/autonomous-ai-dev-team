
from passlib.context import CryptContext

crypt_context = CryptContext(
    schemes=["pbkdf2_sha256"],
    deprecated="auto"
)
