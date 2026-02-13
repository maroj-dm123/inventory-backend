from typing import List

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import (
    Order,
    OrderItem,
    OrderStatusEnum,
    Product,
    StockMovement,
    StockMovementReasonEnum,
)
from ..schemas import OrderCreate


def list_orders(db: Session) -> List[Order]:
    result = db.execute(select(Order))
    return result.scalars().all()


def get_order(db: Session, order_id: int) -> Order | None:
    return db.get(Order, order_id)


def create_order(db: Session, order_in: OrderCreate) -> Order:
    """
    Create an order and deduct stock atomically.
    If any item lacks stock, the order fails and no stock changes are persisted.
    """
    order = Order(
        customer_name=order_in.customer_name,
        status=OrderStatusEnum.PENDING,
    )
    db.add(order)
    db.flush()

    # Lock products rows for update to avoid race conditions
    product_ids = [item.product_id for item in order_in.items]
    products = (
        db.execute(
            select(Product).where(Product.id.in_(product_ids)).with_for_update()
        )
        .scalars()
        .all()
    )
    product_map = {p.id: p for p in products}

    # Validate availability
    for item in order_in.items:
        product = product_map.get(item.product_id)
        if not product:
            raise ValueError(f"Product {item.product_id} not found")
        if product.current_stock < item.quantity:
            order.status = OrderStatusEnum.FAILED
            db.add(order)
            db.commit()
            db.refresh(order)
            return order

    # Deduct stock and create order items
    total_amount = 0
    for item in order_in.items:
        product = product_map[item.product_id]
        product.current_stock -= item.quantity
        db.add(product)

        unit_price = float(product.price)
        line_total = unit_price * item.quantity
        total_amount += line_total

        order_item = OrderItem(
            order_id=order.id,
            product_id=product.id,
            quantity=item.quantity,
            unit_price=unit_price,
            line_total=line_total,
        )
        db.add(order_item)

        movement = StockMovement(
            product_id=product.id,
            change_amount=-item.quantity,
            reason=StockMovementReasonEnum.SALE,
        )
        db.add(movement)

    order.total_amount = total_amount
    order.status = OrderStatusEnum.CONFIRMED
    db.add(order)
    db.commit()
    db.refresh(order)
    return order


