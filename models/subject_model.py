from pydantic import BaseModel, ConfigDict
from typing import Optional

class Subject(BaseModel):
    subject_id: Optional[int] = None
    name: str
    class_id: Optional[int] = None
    icon_name: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)