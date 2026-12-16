/* Run after the full load. Raises an exception if a blocking check fails. */
CREATE TEMP TABLE dq_checks(
  check_name text, status text, actual_value numeric, expected_value numeric, details text
) ON COMMIT PRESERVE ROWS;

INSERT INTO dq_checks SELECT 'Stage customers rows',CASE WHEN count(*)=99441 THEN 'PASS' ELSE 'FAIL' END,count(*),99441,NULL FROM stg.customers;
INSERT INTO dq_checks SELECT 'Stage orders rows',CASE WHEN count(*)=99441 THEN 'PASS' ELSE 'FAIL' END,count(*),99441,NULL FROM stg.orders;
INSERT INTO dq_checks SELECT 'Stage order items rows',CASE WHEN count(*)=112650 THEN 'PASS' ELSE 'FAIL' END,count(*),112650,NULL FROM stg.order_items;
INSERT INTO dq_checks SELECT 'Stage payments rows',CASE WHEN count(*)=103886 THEN 'PASS' ELSE 'FAIL' END,count(*),103886,NULL FROM stg.payments;
INSERT INTO dq_checks SELECT 'Stage reviews rows',CASE WHEN count(*)=99224 THEN 'PASS' ELSE 'FAIL' END,count(*),99224,NULL FROM stg.reviews;
INSERT INTO dq_checks SELECT 'Stage products rows',CASE WHEN count(*)=32951 THEN 'PASS' ELSE 'FAIL' END,count(*),32951,NULL FROM stg.products;
INSERT INTO dq_checks SELECT 'Stage sellers rows',CASE WHEN count(*)=3095 THEN 'PASS' ELSE 'FAIL' END,count(*),3095,NULL FROM stg.sellers;
INSERT INTO dq_checks SELECT 'Stage geolocation full-row dedupe rows',CASE WHEN count(*)=738332 THEN 'PASS' ELSE 'FAIL' END,count(*),738332,NULL FROM stg.geolocation;
INSERT INTO dq_checks SELECT 'Stage category translation rows',CASE WHEN count(*)=71 THEN 'PASS' ELSE 'FAIL' END,count(*),71,NULL FROM stg.category_translation;

INSERT INTO dq_checks SELECT 'Fact orders rows',CASE WHEN count(*)=99441 THEN 'PASS' ELSE 'FAIL' END,count(*),99441,NULL FROM dw.fact_orders;
INSERT INTO dq_checks SELECT 'Fact order items rows',CASE WHEN count(*)=112650 THEN 'PASS' ELSE 'FAIL' END,count(*),112650,NULL FROM dw.fact_order_items;
INSERT INTO dq_checks SELECT 'Fact payments rows',CASE WHEN count(*)=103886 THEN 'PASS' ELSE 'FAIL' END,count(*),103886,NULL FROM dw.fact_payments;
INSERT INTO dq_checks SELECT 'Fact reviews rows retained',CASE WHEN count(*)=(SELECT count(*) FROM stg.reviews) THEN 'PASS' ELSE 'FAIL' END,count(*),(SELECT count(*) FROM stg.reviews),'Review ID is not unique alone' FROM dw.fact_reviews;
INSERT INTO dq_checks SELECT 'Customer dimension rows',CASE WHEN count(*)=99441 THEN 'PASS' ELSE 'FAIL' END,count(*),99441,NULL FROM dw.dim_customer;
INSERT INTO dq_checks SELECT 'Seller dimension rows',CASE WHEN count(*)=3095 THEN 'PASS' ELSE 'FAIL' END,count(*),3095,NULL FROM dw.dim_seller;
INSERT INTO dq_checks SELECT 'Product dimension rows',CASE WHEN count(*)=32951 THEN 'PASS' ELSE 'FAIL' END,count(*),32951,NULL FROM dw.dim_product;

INSERT INTO dq_checks SELECT 'Order ID unique',CASE WHEN count(*)=0 THEN 'PASS' ELSE 'FAIL' END,count(*),0,NULL FROM (SELECT order_id FROM stg.orders GROUP BY order_id HAVING count(*)>1) q;
INSERT INTO dq_checks SELECT 'Customer ID unique in orders',CASE WHEN count(*)=0 THEN 'PASS' ELSE 'FAIL' END,count(*),0,NULL FROM (SELECT customer_id FROM stg.orders GROUP BY customer_id HAVING count(*)>1) q;
INSERT INTO dq_checks SELECT 'Order item composite key unique',CASE WHEN count(*)=0 THEN 'PASS' ELSE 'FAIL' END,count(*),0,NULL FROM (SELECT order_id,order_item_id FROM stg.order_items GROUP BY order_id,order_item_id HAVING count(*)>1) q;
INSERT INTO dq_checks SELECT 'Payment composite key unique',CASE WHEN count(*)=0 THEN 'PASS' ELSE 'FAIL' END,count(*),0,NULL FROM (SELECT order_id,payment_sequential FROM stg.payments GROUP BY order_id,payment_sequential HAVING count(*)>1) q;
INSERT INTO dq_checks SELECT 'Review compound key unique',CASE WHEN count(*)=0 THEN 'PASS' ELSE 'FAIL' END,count(*),0,NULL FROM (SELECT review_id,order_id FROM stg.reviews GROUP BY review_id,order_id HAVING count(*)>1) q;
INSERT INTO dq_checks SELECT 'Translation category unique',CASE WHEN count(*)=0 THEN 'PASS' ELSE 'FAIL' END,count(*),0,NULL FROM (SELECT product_category_name FROM stg.category_translation GROUP BY product_category_name HAVING count(*)>1) q;
INSERT INTO dq_checks SELECT 'Order customer lookups',CASE WHEN count(*)=0 THEN 'PASS' ELSE 'FAIL' END,count(*),0,NULL FROM stg.orders o LEFT JOIN stg.customers c USING(customer_id) WHERE c.customer_id IS NULL;
INSERT INTO dq_checks SELECT 'Item product lookups',CASE WHEN count(*)=0 THEN 'PASS' ELSE 'FAIL' END,count(*),0,NULL FROM stg.order_items i LEFT JOIN stg.products p USING(product_id) WHERE p.product_id IS NULL;
INSERT INTO dq_checks SELECT 'Item seller lookups',CASE WHEN count(*)=0 THEN 'PASS' ELSE 'FAIL' END,count(*),0,NULL FROM stg.order_items i LEFT JOIN stg.sellers s USING(seller_id) WHERE s.seller_id IS NULL;
INSERT INTO dq_checks SELECT 'Child order lookups',CASE WHEN count(*)=0 THEN 'PASS' ELSE 'FAIL' END,count(*),0,NULL FROM (SELECT order_id FROM stg.order_items UNION ALL SELECT order_id FROM stg.payments UNION ALL SELECT order_id FROM stg.reviews) x LEFT JOIN stg.orders o USING(order_id) WHERE o.order_id IS NULL;

INSERT INTO dq_checks SELECT 'Review score range',CASE WHEN count(*)=0 THEN 'PASS' ELSE 'FAIL' END,count(*),0,NULL FROM dw.fact_reviews WHERE review_score NOT BETWEEN 1 AND 5;
INSERT INTO dq_checks SELECT 'Negative item values',CASE WHEN count(*)=0 THEN 'PASS' ELSE 'FAIL' END,count(*),0,NULL FROM dw.fact_order_items WHERE price<0 OR freight_value<0;
INSERT INTO dq_checks SELECT 'Negative payment value',CASE WHEN count(*)=0 THEN 'PASS' ELSE 'FAIL' END,count(*),0,NULL FROM dw.fact_payments WHERE payment_value<0;
INSERT INTO dq_checks SELECT 'Delivered before purchase',CASE WHEN count(*)=0 THEN 'PASS' ELSE 'FAIL' END,count(*),0,NULL FROM dw.fact_orders WHERE delivered_timestamp<purchase_timestamp;
INSERT INTO dq_checks SELECT 'Estimate before purchase',CASE WHEN count(*)=0 THEN 'PASS' ELSE 'FAIL' END,count(*),0,NULL FROM dw.fact_orders WHERE estimated_delivery_timestamp<purchase_timestamp;

INSERT INTO dq_checks SELECT 'Item price reconciles',CASE WHEN abs((SELECT coalesce(sum(price),0) FROM dw.fact_order_items)-(SELECT coalesce(sum(price::numeric),0) FROM stg.order_items))<0.01 THEN 'PASS' ELSE 'FAIL' END,(SELECT coalesce(sum(price),0) FROM dw.fact_order_items),(SELECT coalesce(sum(price::numeric),0) FROM stg.order_items),NULL;
INSERT INTO dq_checks SELECT 'Freight reconciles',CASE WHEN abs((SELECT coalesce(sum(freight_value),0) FROM dw.fact_order_items)-(SELECT coalesce(sum(freight_value::numeric),0) FROM stg.order_items))<0.01 THEN 'PASS' ELSE 'FAIL' END,(SELECT coalesce(sum(freight_value),0) FROM dw.fact_order_items),(SELECT coalesce(sum(freight_value::numeric),0) FROM stg.order_items),NULL;
INSERT INTO dq_checks SELECT 'Payment reconciles',CASE WHEN abs((SELECT coalesce(sum(payment_value),0) FROM dw.fact_payments)-(SELECT coalesce(sum(payment_value::numeric),0) FROM stg.payments))<0.01 THEN 'PASS' ELSE 'FAIL' END,(SELECT coalesce(sum(payment_value),0) FROM dw.fact_payments),(SELECT coalesce(sum(payment_value::numeric),0) FROM stg.payments),NULL;

SELECT check_name,status,actual_value,expected_value,details FROM dq_checks ORDER BY (status='FAIL') DESC,check_name;
DO $$ BEGIN
  IF EXISTS(SELECT 1 FROM dq_checks WHERE status='FAIL') THEN
    RAISE EXCEPTION 'One or more OrderFlow data quality checks failed. Review the result set above.';
  END IF;
END $$;
SELECT 'All OrderFlow PostgreSQL data quality checks passed.' AS result;
