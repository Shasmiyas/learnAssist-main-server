from pydantic import BaseModel
from models.class_model import Class

class SubjectClassDTO(BaseModel):
    subject_id: int
    subject_name: str
    class_details: Class