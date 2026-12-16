CREATE TABLE IF NOT EXISTS dw.fact_orders(
  order_key bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  order_id text NOT NULL UNIQUE, customer_key bigint NOT NULL REFERENCES dw.dim_customer,
  purchase_date_key integer NOT NULL REFERENCES dw.dim_date,
  delivered_date_key integer REFERENCES dw.dim_date,
  estimated_date_key integer REFERENCES dw.dim_date,
  order_status text NOT NULL, purchase_timestamp timestamp NOT NULL,
  approved_timestamp timestamp, carrier_timestamp timestamp,
  delivered_timestamp timestamp, estimated_delivery_timestamp timestamp,
  order_count smallint NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS dw.fact_order_items(
  order_item_key bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  order_id text NOT NULL, order_item_id smallint NOT NULL,
  customer_key bigint NOT NULL REFERENCES dw.dim_customer,
  seller_key bigint NOT NULL REFERENCES dw.dim_seller,
  product_key bigint NOT NULL REFERENCES dw.dim_product,
  order_date_key integer NOT NULL REFERENCES dw.dim_date,
  delivery_date_key integer REFERENCES dw.dim_date,
  item_count smallint NOT NULL DEFAULT 1,
  price numeric(12,2) NOT NULL, freight_value numeric(12,2) NOT NULL,
  UNIQUE(order_id,order_item_id)
);
CREATE TABLE IF NOT EXISTS dw.fact_payments(
  payment_key bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  order_id text NOT NULL, payment_sequential smallint NOT NULL,
  customer_key bigint NOT NULL REFERENCES dw.dim_customer,
  order_date_key integer NOT NULL REFERENCES dw.dim_date,
  payment_type text NOT NULL, payment_installments smallint NOT NULL,
  payment_value numeric(12,2) NOT NULL,
  UNIQUE(order_id,payment_sequential)
);
CREATE TABLE IF NOT EXISTS dw.fact_reviews(
  review_key bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  review_id text NOT NULL, order_id text NOT NULL,
  customer_key bigint NOT NULL REFERENCES dw.dim_customer,
  order_date_key integer NOT NULL REFERENCES dw.dim_date,
  review_date_key integer REFERENCES dw.dim_date,
  review_score smallint NOT NULL CHECK(review_score BETWEEN 1 AND 5),
  review_creation_date timestamp, review_answer_timestamp timestamp
);
