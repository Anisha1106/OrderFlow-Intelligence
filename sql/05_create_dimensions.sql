CREATE TABLE IF NOT EXISTS dw.dim_date(
  date_key integer PRIMARY KEY, full_date date NOT NULL UNIQUE,
  calendar_year smallint NOT NULL, quarter_number smallint NOT NULL,
  month_number smallint NOT NULL, month_name text NOT NULL,
  day_of_month smallint NOT NULL, day_of_week_number smallint NOT NULL,
  day_of_week_name text NOT NULL
);
CREATE TABLE IF NOT EXISTS dw.dim_customer(
  customer_key bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  customer_id text NOT NULL UNIQUE, customer_unique_id text NOT NULL,
  zip_code_prefix text NOT NULL, city text NOT NULL, state text NOT NULL
);
CREATE TABLE IF NOT EXISTS dw.dim_seller(
  seller_key bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  seller_id text NOT NULL UNIQUE, zip_code_prefix text NOT NULL,
  city text NOT NULL, state text NOT NULL
);
CREATE TABLE IF NOT EXISTS dw.dim_product(
  product_key bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  product_id text NOT NULL UNIQUE, category_name text, category_english text,
  weight_g numeric(12,3), length_cm numeric(12,3), height_cm numeric(12,3),
  width_cm numeric(12,3), photos_qty integer
);
