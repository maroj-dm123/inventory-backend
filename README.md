

#  Inventory Management System – Backend

This repository contains a full-stack assessment for a small-to-medium electronics retail store. The system implements a robust inventory engine, concurrency-safe order processing, and an AI-driven demand forecasting feature.

### 🏗️ Overview & Design

* **Stack**: Python, FastAPI, SQLAlchemy, PostgreSQL (via Docker), and scikit-learn for Machine Learning.
* **Architecture**:
* `app/models.py`: SQLAlchemy models including `products`, `orders`, and `stock_movements`.
* `app/crud/`: Core business logic for atomic order processing and inventory reports.
* `app/ml/`: A transparent ML pipeline using linear regression to forecast demand based on historical data.


* **Key Design Decisions**:

* **Concurrency Safety**: Orders use `SELECT ... FOR UPDATE` row locks within a database transaction to prevent overselling.
* **Auditability**: A dedicated `stock_movements` table tracks every stock change (SALE, RESTOCK, ADJUSTMENT).
* **ML Strategy**: Uses per-product linear regression on daily sales to estimate future demand, turning data into actionable restock suggestions.



---

###  Quick Start (Docker Compose)

The easiest way to run the full system (Backend + Database) is using Docker:

1. **Start the containers**:
```bash
docker-compose up --build

```


2. **Access the API**: `http://localhost:8000`
3. **Interactive Documentation**: Swagger UI is available at `http://localhost:8000/docs`.

---

### 🧪 Demo & Data Seeding

To see the system in a "live" state with 50 products and 500 sales entries, run the following in a separate terminal:

1. **Generate Seed Files**:
```bash
python3 seed_full_data.py

```


2. **Push Data to API**:
```bash
python3 load_to_api.py

```



---

### 🖥️ Manager UI (Streamlit)

A frontend dashboard is provided for managers to visualize inventory and run AI forecasts.

1. **Activate Environment**:
```bash
source .venv/bin/activate

```


2. **Install UI Dependencies**:
```bash
pip install streamlit requests

```


3. **Launch Dashboard**:
```bash
streamlit run app_ui.py

```



*Available at: `http://localhost:8501*`



### 🛠️ API Features (Summary)

* **Products**: Full CRUD, manual stock adjustments, and low-stock reporting.
* **Orders**: Validates stock levels; if insufficient, the order is marked `FAILED`. If successful, stock is deducted atomically.
* **Forecasting**:
* `POST /ml/forecast/run`: Trains models on `CONFIRMED` sales history.
* `GET /ml/restock/recommendations`: Calculates `max(0, forecasted_demand - current_stock)` to guide purchasing.



### 🔮 ML Approach & Limitations

* **Model**: Scikit-learn `LinearRegression` fitting `day_index -> quantity_sold`.
* **Logic**: Extrapolates trends to a future horizon to calculate total predicted demand.
* **Limitations**:
* Does not currently account for seasonality (e.g., Black Friday) or holidays.
* Assumes a linear trend; best suited for stable inventory items.




### ✅ Testing & CI

* **Automated Tests**: Run `pytest` to validate stock deduction, failed order logic, and ML accuracy.
* **CI/CD**: GitHub Actions (`ci.yml`) automatically runs tests on every push/PR to ensure system stability.
