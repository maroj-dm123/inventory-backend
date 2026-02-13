from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ...api.deps import get_db_session
from ...crud import ml_forecast as ml_crud
from ...ml.model import forecast_product_demand
from ...schemas import ForecastResult, RestockRecommendation


router = APIRouter(prefix="/ml", tags=["ml"])


@router.post("/forecast/run", response_model=List[ForecastResult])
def run_forecast(
    horizon_days: int = Query(default=30, ge=1),
    model_version: str = Query(default="v1-linear"),
    db: Session = Depends(get_db_session),
):
    """
    Trigger a simple demand forecast based on historical order data
    and store results in the database.
    """
    forecasts = forecast_product_demand(db, horizon_days=horizon_days)
    results: List[ForecastResult] = []
    for product_id, quantity in forecasts.items():
        saved = ml_crud.save_forecast(
            db,
            product_id=product_id,
            horizon_days=horizon_days,
            forecasted_quantity=quantity,
            model_version=model_version,
        )
        results.append(
            ForecastResult(
                product_id=saved.product_id,
                horizon_days=saved.forecast_horizon_days,
                forecasted_quantity=float(saved.forecasted_quantity),
                generated_at=saved.generated_at,
                model_version=saved.model_version,
            )
        )
    return results


@router.get("/forecast/product/{product_id}", response_model=Optional[ForecastResult])
def get_product_forecast(
    product_id: int,
    horizon_days: int = Query(default=30, ge=1),
    db: Session = Depends(get_db_session),
):
    return ml_crud.get_latest_forecast_for_product(
        db, product_id=product_id, horizon_days=horizon_days
    )


@router.get(
    "/restock/recommendations", response_model=List[RestockRecommendation]
)
def restock_recommendations(
    horizon_days: int = Query(default=30, ge=1),
    db: Session = Depends(get_db_session),
):
    return ml_crud.get_restock_recommendations(db, horizon_days=horizon_days)


