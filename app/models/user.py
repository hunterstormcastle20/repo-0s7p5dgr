from pydantic import BaseModel


class User(BaseModel):
    id: int
    name: str
    email: str
    role: str = "user"
    is_active: bool = True
