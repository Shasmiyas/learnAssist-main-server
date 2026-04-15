from fastapi import APIRouter, Request
from db.firestore import db

router = APIRouter()

@router.post("/user/preferences")
async def update_preferences(request: Request, data: dict):
    uid = request.state.user["uid"]

    db.collection("users").document(uid).set(
        data,
        merge=True
    )

    return {"success": True}