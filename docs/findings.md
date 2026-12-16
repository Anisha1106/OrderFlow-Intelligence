# Verified Olist Findings — OrderFlow Intelligence

These findings were calculated from the cleaned Olist CSV tables with decimal arithmetic where currency was summed. Item revenue means the sum of `order_items.price` and excludes freight. Findings describe the supplied dataset only; they do not establish causation or current market conditions.

## 1. A small group of categories contributes about one quarter of item revenue

The dataset contains **R$13,591,643.70** in item price across **112,650** order-item rows. Health & Beauty contributed **R$1,258,681.34 (9.26%)**, Watches & Gifts **R$1,205,005.68 (8.87%)**, and Bed Bath Table **R$1,036,988.68 (7.63%)**. Together, these three categories contributed **R$3,500,675.70 (25.76%)**.

**Recommendation:** Review inventory availability and merchandising for these categories, then test targeted promotions. Check margin and stock-out data before increasing spend; those fields are not part of this dataset.

## 2. Delivery delays are associated with substantially lower review scores

Of **96,476** delivered orders with an estimate, **7,827 (8.11%)** arrived after the estimated timestamp. Among orders with a review and both delivery timestamps, the mean of each order's review-score average was **2.57** for late orders (**7,662 orders**) and **4.29** for orders delivered by the estimate (**88,168 orders**).

**Recommendation:** Prioritize delivery exception tracking and customer updates for orders at risk of missing estimates. This is an association, not proof that lateness alone caused lower ratings.

## 3. Seller item revenue is concentrated in São Paulo state

By seller state, São Paulo sellers account for **R$8,753,396.21 (64.40%)** of item price revenue. Paraná is next at **R$1,261,887.21 (9.28%)**. This groups order-item price by the seller's registered state; it is not customer geography or profit.

**Recommendation:** Review fulfillment capacity and operational dependencies in São Paulo, and compare service levels across seller states before changing allocation.

## 4. Repeat purchasing is limited in the observed records

There are **96,096** distinct `customer_unique_id` identities. **2,997 (3.12%)** appear on more than one customer row, accounting for **6,342 (6.38%)** of the **99,441** customer/order records. The observation window is finite; customers may have purchased outside it.

**Recommendation:** Test a post-purchase retention or replenishment program and track repeat rate over a defined cohort window. Treat this rate as observed repeat behavior in this file, not a lifetime customer rate.

## 5. Item sales value, freight, and payments must remain separate

The source has **112,650** order-item rows and **103,886** payment-sequence rows. Item `price`, `freight_value`, and payment `payment_value` live at different grains. Joining the facts directly can multiply amounts; payment value is not a substitute for merchandise revenue.

**Recommendation:** Keep item, payment, and review facts separate. Reconcile each total to its same-grain source query and label item revenue as excluding freight.

## Reproduction notes

- Source tables: `olist_order_items_dataset.csv`, `olist_products_dataset.csv`, `product_category_name_translation.csv`, `olist_sellers_dataset.csv`, `olist_orders_dataset.csv`, `olist_order_reviews_dataset.csv`, `olist_customers_dataset.csv`.
- Python validator: `python/03_validate.py`.
- SQL reconciliation: `sql/09_data_quality_checks.sql` after staging and warehouse loads.
- The findings were calculated from the processed CSVs and reproduced by `sql/10_findings_queries.sql` on PostgreSQL 16.15. Matching outputs are saved in `data/profile/postgres_findings_results.txt`; the metrics are not Power BI report output.

## Reproduce the warehouse findings

After PostgreSQL loading and checks, run `sql/10_findings_queries.sql`. It returns category revenue share, late delivery rate, late/on-time order-level review averages, item price by seller state, repeat customer counts, and separate item/freight/payment totals. These query results matched the source calculations above in the temporary PostgreSQL 16.15 run; see the saved output log.
