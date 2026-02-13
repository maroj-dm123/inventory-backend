from fastapi import FastAPI

from .api.routes import products, orders, reports, ml
from .db import Base, engine


def create_app() -> FastAPI:
    Base.metadata.create_all(bind=engine)

    app = FastAPI(title="Inventory Management System")

    app.include_router(products.router)
    app.include_router(orders.router)
    app.include_router(reports.router)
    app.include_router(ml.router)

    return app


app = create_app()


