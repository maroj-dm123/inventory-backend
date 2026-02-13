from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ...api.deps import get_db_session
from ...crud import reports as reports_crud
from ...schemas import SalesReportEntry


router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/sales", response_model=List[SalesReportEntry])
def sales_report(
    from_date: Optional[datetime] = Query(default=None),
    to_date: Optional[datetime] = Query(default=None),
    db: Session = Depends(get_db_session),
):
    if not from_date or not to_date:
        # Default: last 30 days
        to_date = datetime.utcnow()
        from_date = to_date.replace(day=max(1, to_date.day - 30))
    return reports_crud.get_sales_report(db, from_date=from_date, to_date=to_date)


