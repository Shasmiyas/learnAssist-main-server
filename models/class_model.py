from pydantic import BaseModel,ConfigDict
from typing import Optional

class Class(BaseModel):
    class_id: Optional[int] = None
    class_name: str
    
    model_config = ConfigDict(from_attributes=True)