from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select, text
from typing import List
from app.database import get_session, engine
from app.models import Product, Order
from app.schemas import OrderCreate, OrderRead, OrderUpdate

router = APIRouter(prefix="/orders", tags=["Orders"])

@router.post("/", response_model=OrderRead, status_code=status.HTTP_201_CREATED,
             responses={409: {"description":"Insufficient stock or conflict","content":{"application/json":{"example":{"detail":"Insufficient stock"}}}}})
def create_order(payload: OrderCreate, session: Session = Depends(get_session)):
    # For SQLite, take an IMMEDIATE transaction to reduce race window
    if engine.url.get_backend_name() == "sqlite":
        session.exec(text("BEGIN IMMEDIATE"))
    product = session.get(Product, payload.product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    if product.stock < payload.quantity:
        raise HTTPException(status_code=409, detail="Insufficient stock")
    product.stock -= payload.quantity
    order = Order(product_id=payload.product_id, quantity=payload.quantity)
    session.add(order)
    session.add(product)
    session.commit()
    session.refresh(order)
    return order

@router.get("/{order_id}", response_model=OrderRead, responses={404: {"content":{"application/json":{"example":{"detail":"Order not found"}}}}})
def get_order(order_id: int, session: Session = Depends(get_session)):
    order = session.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

VALID_TRANSITIONS = {
    "PENDING": {"PAID", "CANCELED"},
    "PAID": {"SHIPPED"},
    "SHIPPED": set(),
    "CANCELED": set(),
}

@router.put("/{order_id}", response_model=OrderRead)
def update_order(order_id: int, payload: OrderUpdate, session: Session = Depends(get_session)):
    order = session.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    if payload.status == order.status:
        return order
    if payload.status not in VALID_TRANSITIONS.get(order.status, set()):
        raise HTTPException(status_code=409, detail=f"Invalid transition {order.status} -> {payload.status}")
    order.status = payload.status
    session.add(order)
    session.commit()
    session.refresh(order)
    return order

@router.delete("/{order_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_order(order_id: int, session: Session = Depends(get_session)):
    order = session.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    # Only allow deletion if PENDING or CANCELED (not paid/shipped to preserve audit)
    if order.status in ("PAID","SHIPPED"):
        raise HTTPException(status_code=409, detail="Deletion not allowed for paid/shipped orders. Cancel instead.")
    session.delete(order)
    session.commit()
    return None
