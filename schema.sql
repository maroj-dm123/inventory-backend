CREATE TABLE products (
    id              SERIAL PRIMARY KEY,
    name            VARCHAR(255) NOT NULL,
    category        VARCHAR(100) NOT NULL,
    price           NUMERIC(10, 2) NOT NULL CHECK (price >= 0),
    current_stock   INTEGER NOT NULL CHECK (current_stock >= 0),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE orders (
    id              SERIAL PRIMARY KEY,
    customer_name   VARCHAR(255),
    status          VARCHAR(20) NOT NULL,
    total_amount    NUMERIC(10, 2) NOT NULL CHECK (total_amount >= 0),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE order_items (
    id              SERIAL PRIMARY KEY,
    order_id        INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    product_id      INTEGER NOT NULL REFERENCES products(id),
    quantity        INTEGER NOT NULL CHECK (quantity > 0),
    unit_price      NUMERIC(10, 2) NOT NULL CHECK (unit_price >= 0),
    line_total      NUMERIC(10, 2) NOT NULL CHECK (line_total >= 0)
);

CREATE TABLE stock_movements (
    id              SERIAL PRIMARY KEY,
    product_id      INTEGER NOT NULL REFERENCES products(id),
    change_amount   INTEGER NOT NULL,
    reason          VARCHAR(20) NOT NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_products_name ON products (name);
CREATE INDEX idx_products_category ON products (category);
CREATE INDEX idx_stock_movements_product_id ON stock_movements (product_id);
CREATE INDEX idx_orders_created_at ON orders (created_at);

CREATE TABLE demand_forecasts (
    id                      SERIAL PRIMARY KEY,
    product_id              INTEGER NOT NULL REFERENCES products(id),
    forecast_horizon_days   INTEGER NOT NULL CHECK (forecast_horizon_days > 0),
    forecasted_quantity     NUMERIC(10, 2) NOT NULL CHECK (forecasted_quantity >= 0),
    generated_at            TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    model_version           VARCHAR(50) NOT NULL
);

CREATE INDEX idx_demand_forecasts_product_horizon
    ON demand_forecasts (product_id, forecast_horizon_days);


