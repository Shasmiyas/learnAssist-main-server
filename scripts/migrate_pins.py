import bcrypt
from google.cloud import firestore
from google.oauth2 import service_account

SERVICE_ACCOUNT = "serviceAccount.json"
PROJECT_ID = "classroom-tts-stt"

creds = service_account.Credentials.from_service_account_file(
    SERVICE_ACCOUNT
)

db = firestore.Client(project=PROJECT_ID, credentials=creds)

users_ref = db.collection("users")
docs = users_ref.stream()

for doc in docs:
    data = doc.to_dict()

    pin = data.get("plainPin")  # TEMP FIELD
    if not pin:
        print(f"Skipping {doc.id} (no plainPin)")
        continue

    hashed = bcrypt.hashpw(
        pin.encode(),
        bcrypt.gensalt(rounds=12)
    ).decode()

    users_ref.document(doc.id).update({
        "pinHash": hashed
    })

    print(f"Updated {doc.id}")

print("Done.")
