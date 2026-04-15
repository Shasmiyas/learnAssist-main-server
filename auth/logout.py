from fastapi import APIRouter, Request
from firebase_admin import auth

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/logout")
def logout(request: Request):
    user = request.state.user
    uid = user["uid"]

    # 🔥 This invalidates all refresh tokens
    auth.revoke_refresh_tokens(uid)

    return {"status": "logged_out"}
