from pydantic import BaseModel
from fastapi import APIRouter, HTTPException
from db.firestore import get_user
from auth.password import verify_pin
from auth.firebase_admin import create_custom_token


router = APIRouter(prefix="/auth", tags=["auth"])

class LoginRequest(BaseModel):
    userId: str
    pin: str

@router.post("/login")
def login(data: LoginRequest):

    user = get_user(data.userId)

    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if "pinHash" not in user:
        raise HTTPException(status_code=500, detail="User misconfigured")

    if not verify_pin(data.pin, user["pinHash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    role = user.get("role")

    claims = {
        "role": role
    }

    # STUDENT
    if role == "student":
        claims["classId"] = user.get("classId")

    # TEACHER
    elif role == "teacher":
        claims["classes"] = user.get("classes", [])

    custom_token = create_custom_token(data.userId, claims)

    return {
        "customToken": custom_token
    }
