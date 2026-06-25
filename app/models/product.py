from pydantic import BaseModel


class Product(BaseModel):
    id: int
    name: str
    price: float
    category: str
    in_stock: bool = True
