# OrderFlow Intelligence — Data Dictionary

## Source tables

| CSV | Grain | Candidate key | Rows | Notes |
|---|---|---|---:|---|
| `olist_customers_dataset.csv` | One customer/order record | `customer_id` | 99,441 | `customer_unique_id` repeats across observed orders; ZIP prefixes are text. |
| `olist_orders_dataset.csv` | One order | `order_id` | 99,441 | `customer_id` is unique in this export. Delivery/approval timestamps may be blank. |
| `olist_order_items_dataset.csv` | One item line in an order | (`order_id`, `order_item_id`) | 112,650 | `price` is item price; `freight_value` is separate. |
| `olist_order_payments_dataset.csv` | One payment sequence for an order | (`order_id`, `payment_sequential`) | 103,886 | `payment_value` is not item revenue. |
| `olist_order_reviews_dataset.csv` | One review source row | (`review_id`, `order_id`) in these files | 99,224 | Review ID and order ID each repeat; title/message can be blank. |
| `olist_products_dataset.csv` | One product | `product_id` | 32,951 | No product name; category and some physical attributes can be blank. |
| `olist_sellers_dataset.csv` | One seller | `seller_id` | 3,095 | No seller name; includes seller city/state/ZIP prefix. |
| `olist_geolocation_dataset.csv` | One ZIP-coordinate observation | No ZIP-only key | 1,000,163 raw / 738,332 processed | Multiple coordinates per ZIP. Exact complete duplicate rows removed. |
| `product_category_name_translation.csv` | One Portuguese-English category mapping | `product_category_name` | 71 | Some product categories have no translation. |

## Source columns by table

### Customers

`customer_id` (row key); `customer_unique_id` (repeat-customer identity); `customer_zip_code_prefix` (text ZIP prefix); `customer_city`; `customer_state`.

### Orders

`order_id` (order key); `customer_id` (customer record); `order_status`; `order_purchase_timestamp`; `order_approved_at`; `order_delivered_carrier_date`; `order_delivered_customer_date`; `order_estimated_delivery_date`.

### Order items

`order_id`, `order_item_id` (composite item key); `product_id`; `seller_id`; `shipping_limit_date`; `price`; `freight_value`.

### Payments

`order_id`, `payment_sequential` (composite payment key); `payment_type`; `payment_installments`; `payment_value`.

### Reviews

`review_id`; `order_id`; `review_score` (1–5); `review_comment_title`; `review_comment_message`; `review_creation_date`; `review_answer_timestamp`.

### Products

`product_id`; `product_category_name`; `product_name_lenght`; `product_description_lenght`; `product_photos_qty`; `product_weight_g`; `product_length_cm`; `product_height_cm`; `product_width_cm`. The source misspells `length` as `lenght` in two field names; raw field spelling is retained for source lineage.

### Sellers

`seller_id`; `seller_zip_code_prefix`; `seller_city`; `seller_state`.

### Geolocation

`geolocation_zip_code_prefix`; `geolocation_lat`; `geolocation_lng`; `geolocation_city`; `geolocation_state`. ZIP prefix repeats, so it must not be used as a unique location row key.

### Category translation

`product_category_name`; `product_category_name_english`.

## Warehouse tables

| Warehouse table | Grain / key | Important columns |
|---|---|---|
| `dw.dim_date` | One row per calendar date; `date_key` | `full_date`, calendar year, quarter, month and weekday fields. Mark as the date table in Power BI. |
| `dw.dim_customer` | One row per `customer_id`; `customer_key` | `customer_unique_id`, ZIP, city, state. |
| `dw.dim_seller` | One row per `seller_id`; `seller_key` | ZIP, city, state. Seller ID is high-cardinality and should be hidden except for seller details. |
| `dw.dim_product` | One row per `product_id`; `product_key` | Original and translated category; selected dimensions/weight/photo count. Product ID retained for joins; hide from casual browsing. |
| `dw.fact_orders` | One row per `order_id` | Customer, purchase/delivery/estimated date keys, order status and timestamps, order-count measure. |
| `dw.fact_order_items` | One row per (`order_id`, `order_item_id`) | Customer, seller, product, order/delivery date keys, price, freight, item-count measure. |
| `dw.fact_payments` | One row per (`order_id`, `payment_sequential`) | Customer, order date, payment type/installments/value. |
| `dw.fact_reviews` | One row per source review row | Customer, order/review date keys, review score and timestamps; review IDs may repeat. |

## Measure meaning

- `Revenue`: sum of item `price`, excluding freight.
- `Freight Value`: sum of item `freight_value`.
- `Payment Value`: sum of `payment_value`, kept separate from revenue.
- `Orders`: count of `FactOrders` rows.
- `Average Order Value`: item revenue divided by distinct item-bearing orders.
- `Average Review Score`: average of review records, not a deduplicated review ID count.
