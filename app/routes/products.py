from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlmodel import Session, select
from typing import List, Optional
from app.database import get_session
from app.models import Product
from app.schemas import ProductCreate, ProductRead, ProductUpdate

router = APIRouter(prefix="/products", tags=["Products"])

@router.post("/", response_model=ProductRead, status_code=status.HTTP_201_CREATED,
             responses={409: {"description": "Duplicate SKU", "content": {"application/json": {"example": {"detail":"SKU already exists"}}}}})
def create_product(payload: ProductCreate, session: Session = Depends(get_session)):
    existing = session.exec(select(Product).where(Product.sku == payload.sku)).first()
    if existing:
        raise HTTPException(status_code=409, detail="SKU already exists")
    product = Product(**payload.dict())
    session.add(product)
    session.commit()
    session.refresh(product)
    return product

@router.get("/", response_model=List[ProductRead])
def list_products(limit: Optional[int] = Query(default=None, ge=1, le=100), session: Session = Depends(get_session)):
    stmt = select(Product)
    results = session.exec(stmt).all()
    if limit:
        results = results[:limit]
    return results

@router.get("/{product_id}", response_model=ProductRead, responses={404: {"content": {"application/json": {"example": {"detail":"Product not found"}}}}})
def get_product(product_id: int, session: Session = Depends(get_session)):
    product = session.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@router.put("/{product_id}", response_model=ProductRead, responses={404: {"content": {"application/json": {"example":{"detail":"Product not found"}}}}})
def update_product(product_id: int, payload: ProductUpdate, session: Session = Depends(get_session)):
    product = session.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    data = payload.dict(exclude_unset=True)
    if "sku" in data:
        existing = session.exec(select(Product).where(Product.sku == data["sku"], Product.id != product_id)).first()
        if existing:
            raise HTTPException(status_code=409, detail="SKU already exists")
    for k, v in data.items():
        setattr(product, k, v)
    session.add(product)
    session.commit()
    session.refresh(product)
    return product

@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT, responses={404: {"content": {"application/json": {"example":{"detail":"Product not found"}}}}})
def delete_product(product_id: int, session: Session = Depends(get_session)):
    product = session.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    session.delete(product)
    session.commit()
    return None
