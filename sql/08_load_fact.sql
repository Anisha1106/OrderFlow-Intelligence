INSERT INTO dw.fact_orders(order_id,customer_key,purchase_date_key,delivered_date_key,estimated_date_key,order_status,purchase_timestamp,approved_timestamp,carrier_timestamp,delivered_timestamp,estimated_delivery_timestamp)
SELECT o.order_id,c.customer_key,to_char(o.order_purchase_timestamp::timestamp::date,'YYYYMMDD')::integer,
       to_char(NULLIF(o.order_delivered_customer_date,'')::timestamp::date,'YYYYMMDD')::integer,
       to_char(NULLIF(o.order_estimated_delivery_date,'')::timestamp::date,'YYYYMMDD')::integer,
       o.order_status,o.order_purchase_timestamp::timestamp,
       NULLIF(o.order_approved_at,'')::timestamp,NULLIF(o.order_delivered_carrier_date,'')::timestamp,
       NULLIF(o.order_delivered_customer_date,'')::timestamp,NULLIF(o.order_estimated_delivery_date,'')::timestamp
FROM stg.orders o JOIN dw.dim_customer c USING(customer_id);

INSERT INTO dw.fact_order_items(order_id,order_item_id,customer_key,seller_key,product_key,order_date_key,delivery_date_key,price,freight_value)
SELECT i.order_id,i.order_item_id::smallint,c.customer_key,s.seller_key,p.product_key,
       to_char(o.order_purchase_timestamp::timestamp::date,'YYYYMMDD')::integer,
       to_char(NULLIF(o.order_delivered_customer_date,'')::timestamp::date,'YYYYMMDD')::integer,
       i.price::numeric(12,2),i.freight_value::numeric(12,2)
FROM stg.order_items i JOIN stg.orders o USING(order_id)
JOIN dw.dim_customer c USING(customer_id) JOIN dw.dim_seller s USING(seller_id)
JOIN dw.dim_product p USING(product_id);

INSERT INTO dw.fact_payments(order_id,payment_sequential,customer_key,order_date_key,payment_type,payment_installments,payment_value)
SELECT p.order_id,p.payment_sequential::smallint,c.customer_key,
       to_char(o.order_purchase_timestamp::timestamp::date,'YYYYMMDD')::integer,
       p.payment_type,p.payment_installments::smallint,p.payment_value::numeric(12,2)
FROM stg.payments p JOIN stg.orders o USING(order_id) JOIN dw.dim_customer c USING(customer_id);

INSERT INTO dw.fact_reviews(review_id,order_id,customer_key,order_date_key,review_date_key,review_score,review_creation_date,review_answer_timestamp)
SELECT r.review_id,r.order_id,c.customer_key,
       to_char(o.order_purchase_timestamp::timestamp::date,'YYYYMMDD')::integer,
       to_char(NULLIF(r.review_creation_date,'')::timestamp::date,'YYYYMMDD')::integer,
       r.review_score::smallint,NULLIF(r.review_creation_date,'')::timestamp,
       NULLIF(r.review_answer_timestamp,'')::timestamp
FROM stg.reviews r JOIN stg.orders o USING(order_id) JOIN dw.dim_customer c USING(customer_id);
