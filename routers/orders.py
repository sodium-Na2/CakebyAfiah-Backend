import os
from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import List
import jwt

load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM", "HS256")

router = APIRouter(prefix="/orders", tags=["Orders"])

ORDERS_DB = []

class OrderItemSchema(BaseModel):
    cake_id: int
    quantity: int

class OrderCreateSchema(BaseModel):
    access_token: str
    items: List[OrderItemSchema]
    payment_method: str
    distance_in_km: float
    delivery_address: str

@router.post("/", status_code=status.HTTP_201_CREATED)
def create_order(order_data: OrderCreateSchema):
    try:
        payload = jwt.decode(order_data.access_token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
            
        new_order = {
            "id": len(ORDERS_DB) + 1,
            "user": email,
            "items": [item.dict() for item in order_data.items],
            "payment_method": order_data.payment_method,
            "distance_in_km": order_data.distance_in_km,
            "delivery_address": order_data.delivery_address,
            "status": "Pending"
        }
        ORDERS_DB.append(new_order)
            
        return {
            "status": "success", 
            "message": "Order created successfully", 
            "order": new_order
        }
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="Could not validate credentials, token might be altered or expired"
        )

@router.get("/me", response_model=List[dict])
def get_my_orders(access_token: str):
    try:
        payload = jwt.decode(access_token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
        
        user_orders = [order for order in ORDERS_DB if order["user"] == email]
        return user_orders
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials"
        )