from pydantic import BaseModel

class User(BaseModel):
    uid: str
    role: str
    classId: str | None = None
