
import os

from cryptography.fernet import Fernet
from dotenv import load_dotenv

load_dotenv()

ENCRYPTION_KEY = os.getenv("KEYCLOAK_TOKEN_ENCRYPTION_KEY")

if not ENCRYPTION_KEY:
    raise RuntimeError(
        "KEYCLOAK_TOKEN_ENCRYPTION_KEY is not configured."
    )

fernet = Fernet(ENCRYPTION_KEY.encode())


def encrypt_token(token: str) -> str:
    """Encrypt a Keycloak token before database storage."""
    return fernet.encrypt(token.encode()).decode()


def decrypt_token(encrypted_token: str) -> str:
    """Decrypt a Keycloak token retrieved from database storage."""
    return fernet.decrypt(encrypted_token.encode()).decode()
