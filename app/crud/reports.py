from datetime import datetime
from typing import List

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..models import Order, OrderItem, Product
from ..schemas import LowStockProduct, SalesReportEntry


def get_low_stock_products(
    db: Session, threshold: int = 10
) -> List[LowStockProduct]:
    result = db.execute(
        select(Product).where(Product.current_stock <= threshold)
    ).scalars()
    products = result.all()
    return [
        LowStockProduct(
            id=p.id, name=p.name, category=p.category, current_stock=p.current_stock
        )
        for p in products
    ]


def get_sales_report(
    db: Session, from_date: datetime, to_date: datetime
) -> List[SalesReportEntry]:
    q = (
        select(
            OrderItem.product_id,
            Product.name,
            func.sum(OrderItem.quantity),
            func.sum(OrderItem.line_total),
        )
        .join(Order, Order.id == OrderItem.order_id)
        .join(Product, Product.id == OrderItem.product_id)
        .where(Order.created_at >= from_date, Order.created_at <= to_date)
        .group_by(OrderItem.product_id, Product.name)
    )
    rows = db.execute(q).all()
    return [
        SalesReportEntry(
            product_id=row[0],
            product_name=row[1],
            total_quantity=int(row[2]),
            total_revenue=float(row[3]),
        )
        for row in rows
    ]


