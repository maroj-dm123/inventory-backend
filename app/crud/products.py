from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import Product, StockMovement, StockMovementReasonEnum
from ..schemas import ProductCreate, ProductUpdate


def list_products(
    db: Session, name: Optional[str] = None, category: Optional[str] = None
) -> List[Product]:
    query = select(Product)
    if name:
        query = query.where(Product.name.ilike(f"%{name}%"))
    if category:
        query = query.where(Product.category == category)
    result = db.execute(query)
    return result.scalars().all()


def get_product(db: Session, product_id: int) -> Optional[Product]:
    return db.get(Product, product_id)


def create_product(db: Session, product_in: ProductCreate) -> Product:
    product = Product(
        name=product_in.name,
        category=product_in.category,
        price=product_in.price,
        current_stock=product_in.initial_stock,
    )
    db.add(product)
    db.flush()

    if product_in.initial_stock:
        movement = StockMovement(
            product_id=product.id,
            change_amount=product_in.initial_stock,
            reason=StockMovementReasonEnum.RESTOCK,
        )
        db.add(movement)

    db.commit()
    db.refresh(product)
    return product


def update_product(db: Session, product: Product, product_in: ProductUpdate) -> Product:
    data = product_in.model_dump(exclude_unset=True)
    for field, value in data.items():
        setattr(product, field, value)
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def adjust_stock(
    db: Session, product: Product, delta: int, reason: str
) -> Product:
    new_stock = product.current_stock + delta
    if new_stock < 0:
        raise ValueError("Stock cannot become negative")
    product.current_stock = new_stock
    db.add(product)

    movement = StockMovement(
        product_id=product.id,
        change_amount=delta,
        reason=reason,
    )
    db.add(movement)

    db.commit()
    db.refresh(product)
    return product


