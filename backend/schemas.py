from pydantic import BaseModel, ConfigDict
from typing import List, Optional
from datetime import datetime

class UserBase(BaseModel):
    name: str
    email: str

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    email: str
    password: str

class UserResponse(UserBase):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str

class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    image_url: Optional[str] = None
    tags: Optional[str] = None

class ProductResponse(ProductBase):
    id: int
    category_id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class InteractionCreate(BaseModel):
    product_id: int
    interaction_type: str
    rating: Optional[float] = None
