from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from ...api.deps import get_db_session
from ...crud import products as products_crud
from ...schemas import (
    ProductCreate,
    ProductRead,
    ProductUpdate,
    StockAdjustment,
    LowStockProduct,
)
from ...crud import reports as reports_crud


router = APIRouter(prefix="/products", tags=["products"])


@router.get("", response_model=List[ProductRead])
def list_products(
    name: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    db: Session = Depends(get_db_session),
):
    return products_crud.list_products(db, name=name, category=category)


@router.get("/{product_id}", response_model=ProductRead)
def get_product(product_id: int, db: Session = Depends(get_db_session)):
    product = products_crud.get_product(db, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    return product


@router.post("", response_model=ProductRead, status_code=status.HTTP_201_CREATED)
def create_product(product_in: ProductCreate, db: Session = Depends(get_db_session)):
    return products_crud.create_product(db, product_in)


@router.put("/{product_id}", response_model=ProductRead)
def update_product(
    product_id: int, product_in: ProductUpdate, db: Session = Depends(get_db_session)
):
    product = products_crud.get_product(db, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    return products_crud.update_product(db, product, product_in)


@router.patch("/{product_id}/stock", response_model=ProductRead)
def adjust_stock(
    product_id: int,
    payload: StockAdjustment,
    db: Session = Depends(get_db_session),
):
    product = products_crud.get_product(db, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    try:
        return products_crud.adjust_stock(
            db, product, delta=payload.delta, reason=payload.reason
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))


@router.get("/reports/low-stock", response_model=List[LowStockProduct])
def low_stock_report(
    threshold: int = Query(default=10, ge=0),
    db: Session = Depends(get_db_session),
):
    return reports_crud.get_low_stock_products(db, threshold=threshold)


