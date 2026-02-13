from datetime import datetime
from typing import List

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import DemandForecast
from ..schemas import ForecastResult, RestockRecommendation


def save_forecast(
    db: Session,
    product_id: int,
    horizon_days: int,
    forecasted_quantity: float,
    model_version: str,
) -> DemandForecast:
    forecast = DemandForecast(
        product_id=product_id,
        forecast_horizon_days=horizon_days,
        forecasted_quantity=forecasted_quantity,
        model_version=model_version,
    )
    db.add(forecast)
    db.commit()
    db.refresh(forecast)
    return forecast


def get_latest_forecast_for_product(
    db: Session, product_id: int, horizon_days: int
) -> ForecastResult | None:
    stmt = (
        select(DemandForecast)
        .where(
            DemandForecast.product_id == product_id,
            DemandForecast.forecast_horizon_days == horizon_days,
        )
        .order_by(DemandForecast.generated_at.desc())
    )
    row = db.execute(stmt).scalars().first()
    if not row:
        return None
    return ForecastResult(
        product_id=row.product_id,
        horizon_days=row.forecast_horizon_days,
        forecasted_quantity=float(row.forecasted_quantity),
        generated_at=row.generated_at,
        model_version=row.model_version,
    )


def get_restock_recommendations(
    db: Session, horizon_days: int
) -> List[RestockRecommendation]:
    """
    Very simple approach: for each forecast row for the horizon, compare with
    current stock and compute deficit as recommended restock.
    """
    stmt = select(DemandForecast).where(
        DemandForecast.forecast_horizon_days == horizon_days
    )
    forecasts = db.execute(stmt).scalars().all()
    recommendations: List[RestockRecommendation] = []
    for f in forecasts:
        current_stock = int(f.product.current_stock)  # type: ignore[attr-defined]
        demand = float(f.forecasted_quantity)
        restock = max(0.0, demand - current_stock)
        recommendations.append(
            RestockRecommendation(
                product_id=f.product_id,
                current_stock=current_stock,
                forecasted_demand=demand,
                recommended_restock=restock,
            )
        )
    return recommendations


