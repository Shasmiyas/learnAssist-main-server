from pydantic import BaseModel,ConfigDict
from typing import List
from models.subject_model import Subject

class ClassSubjectDTO(BaseModel):
    class_id: int
    class_name: str
    subjects: List[Subject]
    
    model_config = ConfigDict(from_attributes=True)