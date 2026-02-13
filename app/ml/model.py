from __future__ import annotations

from collections import defaultdict
from datetime import datetime
from typing import Dict, Iterable, Tuple

import numpy as np
from sklearn.linear_model import LinearRegression
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..models import Order, OrderItem


def _load_daily_sales(db: Session) -> Dict[int, Dict[datetime, int]]:
    """
    Aggregate historical daily sales quantity per product from orders.
    Returns: {product_id: {date: quantity_sold}}
    """
    stmt = (
        select(
            OrderItem.product_id,
            func.date_trunc("day", Order.created_at),
            func.sum(OrderItem.quantity),
        )
        .join(Order, Order.id == OrderItem.order_id)
        .where(Order.status == "CONFIRMED")
        .group_by(OrderItem.product_id, func.date_trunc("day", Order.created_at))
    )
    rows = db.execute(stmt).all()
    data: Dict[int, Dict[datetime, int]] = defaultdict(dict)
    for product_id, day, qty in rows:
        data[int(product_id)][day.date()] = int(qty)
    return data


def _fit_linear_trend(
    series: Dict[datetime, int]
) -> Tuple[LinearRegression | None, int]:
    """
    Fit a simple linear regression over time index -> quantity.
    Returns (model, last_index).
    """
    if not series:
        return None, 0
    # Sort by date
    sorted_items = sorted(series.items(), key=lambda kv: kv[0])
    xs = np.arange(len(sorted_items)).reshape(-1, 1)
    ys = np.array([v for _, v in sorted_items], dtype=float)
    model = LinearRegression()
    model.fit(xs, ys)
    last_index = len(sorted_items) - 1
    return model, last_index


def forecast_product_demand(
    db: Session, horizon_days: int = 30
) -> Dict[int, float]:
    """
    Very simple ML: for each product, fit a linear regression on daily
    sales volume and extrapolate horizon_days ahead.
    Returns: {product_id: forecasted_quantity_over_horizon}.
    """
    daily_sales = _load_daily_sales(db)
    forecasts: Dict[int, float] = {}
    for product_id, series in daily_sales.items():
        model, last_idx = _fit_linear_trend(series)
        if model is None:
            continue
        # Forecast average daily demand at horizon endpoint
        future_idx = last_idx + horizon_days
        y_future = float(model.predict(np.array([[future_idx]]))[0])
        y_future = max(0.0, y_future)
        # Approximate total demand over horizon as average * horizon
        total = y_future * horizon_days
        forecasts[product_id] = float(total)
    return forecasts


