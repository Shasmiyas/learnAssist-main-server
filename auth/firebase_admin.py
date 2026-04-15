import firebase_admin
from firebase_admin import credentials, auth
from config import FIREBASE_SERVICE_ACCOUNT

if not firebase_admin._apps:
    cred = credentials.Certificate(FIREBASE_SERVICE_ACCOUNT)
    firebase_admin.initialize_app(cred)

def create_custom_token(user_id: str, claims: dict):

    token = auth.create_custom_token(
        user_id,
        claims
    )
    return token.decode("utf-8")

def verify_id_token(id_token: str) -> dict:
    return auth.verify_id_token(id_token)
