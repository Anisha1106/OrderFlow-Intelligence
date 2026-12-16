/* Reproduce headline findings from the loaded OrderFlow warehouse. */
WITH category_sales AS (
  SELECT coalesce(p.category_english,p.category_name,'Uncategorized') AS category,sum(i.price) AS item_revenue
  FROM dw.fact_order_items i JOIN dw.dim_product p USING(product_key)
  GROUP BY coalesce(p.category_english,p.category_name,'Uncategorized')
)
SELECT category,item_revenue,round(100.0*item_revenue/nullif(sum(item_revenue) OVER(),0),2) AS revenue_share_pct
FROM category_sales ORDER BY item_revenue DESC LIMIT 10;

SELECT count(*) AS delivered_orders_with_estimate,
       count(*) FILTER (WHERE delivered_timestamp>estimated_delivery_timestamp) AS late_orders,
       round(100.0*count(*) FILTER (WHERE delivered_timestamp>estimated_delivery_timestamp)/nullif(count(*),0),2) AS late_rate_pct
FROM dw.fact_orders WHERE delivered_timestamp IS NOT NULL AND estimated_delivery_timestamp IS NOT NULL;

WITH review_by_order AS (
  SELECT order_id,avg(review_score::numeric) AS order_average_score,count(*) AS review_rows
  FROM dw.fact_reviews GROUP BY order_id
), delivery_group AS (
  SELECT CASE WHEN o.delivered_timestamp>o.estimated_delivery_timestamp THEN 'Late' ELSE 'On time' END AS delivery_result,
         o.order_id,r.order_average_score,r.review_rows
  FROM dw.fact_orders o JOIN review_by_order r USING(order_id)
  WHERE o.delivered_timestamp IS NOT NULL AND o.estimated_delivery_timestamp IS NOT NULL
)
SELECT delivery_result,count(*) AS orders_with_reviews,sum(review_rows) AS review_rows,avg(order_average_score) AS mean_of_order_average_scores
FROM delivery_group GROUP BY delivery_result ORDER BY delivery_result;

SELECT s.state AS seller_state,sum(i.price) AS item_revenue,
       round(100.0*sum(i.price)/nullif(sum(sum(i.price)) OVER(),0),2) AS revenue_share_pct
FROM dw.fact_order_items i JOIN dw.dim_seller s USING(seller_key)
GROUP BY s.state ORDER BY item_revenue DESC;

WITH orders_per_identity AS (
  SELECT c.customer_unique_id,count(DISTINCT o.order_id) AS observed_orders
  FROM dw.dim_customer c JOIN dw.fact_orders o USING(customer_key)
  GROUP BY c.customer_unique_id
)
SELECT count(*) AS customer_identities,
       count(*) FILTER (WHERE observed_orders>1) AS repeat_identities,
       round(100.0*count(*) FILTER (WHERE observed_orders>1)/nullif(count(*),0),2) AS repeat_identity_pct,
       sum(observed_orders) FILTER (WHERE observed_orders>1) AS orders_from_repeat_identities
FROM orders_per_identity;

SELECT 'Item price' AS measure_name,count(*) AS source_rows,sum(price) AS amount FROM dw.fact_order_items
UNION ALL SELECT 'Freight',count(*),sum(freight_value) FROM dw.fact_order_items
UNION ALL SELECT 'Payment value',count(*),sum(payment_value) FROM dw.fact_payments;
