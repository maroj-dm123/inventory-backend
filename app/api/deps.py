from fastapi import Depends
from sqlalchemy.orm import Session

from ..db import get_db

# It provides the database connection to the routes.
def get_db_session(db: Session = Depends(get_db)) -> Session:
    return db


