/* Full refresh: facts are deleted first so dimension foreign keys remain valid. */
DELETE FROM dw.fact_reviews;
DELETE FROM dw.fact_payments;
DELETE FROM dw.fact_order_items;
DELETE FROM dw.fact_orders;
DELETE FROM dw.dim_product;
DELETE FROM dw.dim_seller;
DELETE FROM dw.dim_customer;
DELETE FROM dw.dim_date;
ALTER TABLE dw.dim_product ALTER COLUMN product_key RESTART WITH 1;
ALTER TABLE dw.dim_seller ALTER COLUMN seller_key RESTART WITH 1;
ALTER TABLE dw.dim_customer ALTER COLUMN customer_key RESTART WITH 1;
ALTER TABLE dw.fact_orders ALTER COLUMN order_key RESTART WITH 1;
ALTER TABLE dw.fact_order_items ALTER COLUMN order_item_key RESTART WITH 1;
ALTER TABLE dw.fact_payments ALTER COLUMN payment_key RESTART WITH 1;
ALTER TABLE dw.fact_reviews ALTER COLUMN review_key RESTART WITH 1;

INSERT INTO dw.dim_customer(customer_id,customer_unique_id,zip_code_prefix,city,state)
SELECT customer_id,customer_unique_id,customer_zip_code_prefix,customer_city,customer_state FROM stg.customers;
INSERT INTO dw.dim_seller(seller_id,zip_code_prefix,city,state)
SELECT seller_id,seller_zip_code_prefix,seller_city,seller_state FROM stg.sellers;
INSERT INTO dw.dim_product(product_id,category_name,category_english,weight_g,length_cm,height_cm,width_cm,photos_qty)
SELECT p.product_id,NULLIF(p.product_category_name,''),NULLIF(t.product_category_name_english,''),
       NULLIF(p.product_weight_g,'')::numeric,NULLIF(p.product_length_cm,'')::numeric,
       NULLIF(p.product_height_cm,'')::numeric,NULLIF(p.product_width_cm,'')::numeric,
       NULLIF(p.product_photos_qty,'')::integer
FROM stg.products p LEFT JOIN stg.category_translation t USING(product_category_name);

WITH date_values AS (
  SELECT NULLIF(order_purchase_timestamp,'')::timestamp::date d FROM stg.orders
  UNION ALL SELECT NULLIF(order_delivered_customer_date,'')::timestamp::date FROM stg.orders
  UNION ALL SELECT NULLIF(order_estimated_delivery_date,'')::timestamp::date FROM stg.orders
  UNION ALL SELECT NULLIF(review_creation_date,'')::timestamp::date FROM stg.reviews
), bounds AS (SELECT min(d) start_date,max(d) end_date FROM date_values WHERE d IS NOT NULL)
INSERT INTO dw.dim_date(date_key,full_date,calendar_year,quarter_number,month_number,month_name,day_of_month,day_of_week_number,day_of_week_name)
SELECT to_char(d::date,'YYYYMMDD')::integer,d::date,
       extract(year FROM d)::smallint,extract(quarter FROM d)::smallint,
       extract(month FROM d)::smallint,to_char(d,'FMMonth'),extract(day FROM d)::smallint,
       extract(isodow FROM d)::smallint,to_char(d,'FMDay')
FROM bounds,generate_series(start_date,end_date,interval '1 day') AS d;
