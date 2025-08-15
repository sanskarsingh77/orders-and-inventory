from typing import Optional, Literal
from datetime import datetime
from pydantic import BaseModel, Field

class ProductCreate(BaseModel):
    sku: str = Field(..., examples=["SOCK-BLACK-XL"])
    name: str = Field(..., examples=["Black Socks XL"])
    price: float = Field(..., gt=0, examples=[9.99])
    stock: int = Field(..., ge=0, examples=[100])

class ProductUpdate(BaseModel):
    sku: Optional[str] = None
    name: Optional[str] = None
    price: Optional[float] = Field(None, gt=0)
    stock: Optional[int] = Field(None, ge=0)

class ProductRead(BaseModel):
    id: int
    sku: str
    name: str
    price: float
    stock: int

    class Config:
        from_attributes = True

class OrderCreate(BaseModel):
    product_id: int
    quantity: int = Field(..., gt=0)

class OrderUpdate(BaseModel):
    # Allow only status changes and not arbitrary field mutations
    status: Literal["PENDING","PAID","SHIPPED","CANCELED"]

class OrderRead(BaseModel):
    id: int
    product_id: int
    quantity: int
    status: Literal["PENDING","PAID","SHIPPED","CANCELED"]
    created_at: datetime

    class Config:
        from_attributes = True
