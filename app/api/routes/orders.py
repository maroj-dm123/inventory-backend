from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ...api.deps import get_db_session
from ...crud import orders as orders_crud
from ...schemas import OrderCreate, OrderRead


router = APIRouter(prefix="/orders", tags=["orders"])


@router.get("", response_model=List[OrderRead])
def list_orders(db: Session = Depends(get_db_session)):
    return orders_crud.list_orders(db)


@router.get("/{order_id}", response_model=OrderRead)
def get_order(order_id: int, db: Session = Depends(get_db_session)):
    order = orders_crud.get_order(db, order_id)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    return order


@router.post("", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
def create_order(order_in: OrderCreate, db: Session = Depends(get_db_session)):
    try:
        order = orders_crud.create_order(db, order_in)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
        )
    return order


