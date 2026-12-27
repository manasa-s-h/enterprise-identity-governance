
import os

from authlib.integrations.starlette_client import OAuth
from dotenv import load_dotenv

load_dotenv()

KEYCLOAK_ISSUER = os.getenv("KEYCLOAK_ISSUER")
KEYCLOAK_BFF_CLIENT_ID = os.getenv("KEYCLOAK_BFF_CLIENT_ID")
KEYCLOAK_BFF_CLIENT_SECRET = os.getenv("KEYCLOAK_BFF_CLIENT_SECRET")

if not all([
    KEYCLOAK_ISSUER,
    KEYCLOAK_BFF_CLIENT_ID,
    KEYCLOAK_BFF_CLIENT_SECRET,
]):
    raise RuntimeError(
        "Keycloak BFF configuration is incomplete. "
        "Check the required environment variables."
    )

oauth = OAuth()

oauth.register(
    name="keycloak",
    client_id=KEYCLOAK_BFF_CLIENT_ID,
    client_secret=KEYCLOAK_BFF_CLIENT_SECRET,
    server_metadata_url=(
        f"{KEYCLOAK_ISSUER}/.well-known/openid-configuration"
    ),
    client_kwargs={
        "scope": "openid profile email",
        "code_challenge_method": "S256",
    },
)
