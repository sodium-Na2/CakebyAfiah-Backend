import os
from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import List
import jwt

load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM", "HS256")

router = APIRouter(prefix="/cakes", tags=["Cakes Management"])

CAKES_DB = [
    {"id": 1, "name": "Chocolate Fudge Cake", "price": 1200, "description": "Rich chocolate cake with fudge icing"},
    {"id": 2, "name": "Red Velvet Cake", "price": 1500, "description": "Classic red velvet with cream cheese frosting"},
    {"id": 3, "name": "Vanilla Bean Cake", "price": 1000, "description": "Simple and elegant vanilla cake"}
]

class CakeCreateSchema(BaseModel):
    access_token: str
    name: str
    price: float
    description: str

@router.get("/", response_model=List[dict])
def get_all_cakes():
    return CAKES_DB

@router.post("/", status_code=status.HTTP_201_CREATED)
def add_new_cake(cake_data: CakeCreateSchema):
    try:
        payload = jwt.decode(cake_data.access_token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        
        if email is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid admin token")
        
        new_cake = {
            "id": len(CAKES_DB) + 1,
            "name": cake_data.name,
            "price": cake_data.price,
            "description": cake_data.description
        }
        CAKES_DB.append(new_cake)
        
        return {
            "status": "success",
            "message": "New cake added successfully by Admin!",
            "cake": new_cake
        }
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate admin credentials"
        )