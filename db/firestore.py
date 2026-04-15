from google.cloud import firestore
from google.oauth2 import service_account
from config import FIREBASE_SERVICE_ACCOUNT, PROJECT_ID

credentials = service_account.Credentials.from_service_account_file(
    FIREBASE_SERVICE_ACCOUNT
)

db = firestore.Client(
    project=PROJECT_ID,
    credentials=credentials,
)

def get_user(user_id: str):
    doc = db.collection("users").document(user_id).get()
    return doc.to_dict() if doc.exists else None
