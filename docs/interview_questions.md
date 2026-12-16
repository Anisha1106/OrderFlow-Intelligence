# 15 Power BI Developer Interview Questions and Answers

Use these as practice answers; explain what you built and what remains to be verified honestly.

### 1. Tell me about your OrderFlow Intelligence project.
I built an Olist e-commerce analytics pipeline design. Python profiles and cleans nine source tables, PostgreSQL staging feeds a dimensional model with separate order, item, payment, and review facts, and Power BI is planned around sales, delivery/reviews, and seller/product analysis. Python source checks passed, and 34 PostgreSQL checks passed on a temporary PostgreSQL 16.15 instance. The persistent database connection and final PBIX still need setup in the user environment.

### 2. Why did you create separate fact tables?
The source tables have different grains. One order can have several item lines and payments, and review rows can repeat orders and review IDs. Joining these facts before aggregation can multiply amounts. Separate facts preserve their grains and measures.

### 3. What is the grain of each fact?
`FactOrders` is one row per order. `FactOrderItems` is one row per order and item sequence. `FactPayments` is one row per order and payment sequence. `FactReviews` preserves one source review row.

### 4. How did you decide which duplicates to remove?
I compared every column in a row and removed only full-row duplicates after trimming cell-edge whitespace. I did not deduplicate customers by `customer_unique_id` or reviews by `review_id`, because those values repeat for valid reasons. The only full-row duplicates found were in geolocation.

### 5. What is the difference between `customer_id` and `customer_unique_id`?
`customer_id` is unique per customer record/order in this export. `customer_unique_id` identifies the same observed customer across records and is used to analyze repeat behavior.

### 6. Why is average order value not calculated from payments?
Payment rows have their own sequence grain and can be multiple per order. I define merchandise AOV as item price divided by distinct orders with item rows. Payment value is a separate reconciliation and cash measure.

### 7. How do you calculate late delivery rate?
I compare actual customer delivery timestamp with estimated delivery timestamp. The denominator includes only delivered orders where both timestamps exist. The SQL and DAX use that same definition.

### 8. How do you handle multiple dates in Power BI?
I use one marked `DimDate` table with an active order-date relationship and inactive delivery/review date relationships. `USERELATIONSHIP` activates the intended date role inside a measure such as revenue by delivery date.

### 9. What does your revenue measure include?
It is the sum of order item `price`. Freight and payment value are displayed separately, avoiding double counting across fact grains.

### 10. How did you validate the pipeline?
The Python validator checks row counts, keys, relationships, timestamps, review scores, and nonnegative item/payment values. SQL checks are written to compare stage/fact counts, dimension lookups, grain keys, and additive totals. The 34 SQL checks passed on a temporary PostgreSQL 16.15 instance; I would rerun them against the target PostgreSQL before final sign-off.

### 11. How does the report support repeat-customer analysis?
It groups customer rows by `customer_unique_id` and counts identities with more than one order in the current filter context. It describes observed repeats in this dataset window, not lifetime behavior.

### 12. Why did you leave geolocation out of the reporting star?
The ZIP prefix repeats across many coordinate points. Treating it as a unique ZIP dimension could misstate the data. The source is retained in staging for future spatial modeling if a validated aggregation rule is agreed.

### 13. How would you implement seller-state row-level security?
Seller state can filter item rows because each item identifies a seller. Payments, reviews, and orders do not have seller keys. I would define whether a state may see an order-level row when any item in that order belongs to a seller in that state, implement that mapping, test it with sample users/roles, and document that mixed-state orders may be visible to more than one state.

### 14. What is the difference between a calculated column and a measure?
A calculated column is evaluated per row and stored in the model. A measure is calculated at query time under the current filter context. Revenue, AOV, late rate, and review average are measures because they aggregate dynamically.

### 15. How would you optimize this model?
Keep a star layout, use integer surrogate keys, hide raw high-cardinality IDs where users do not need them, avoid loading unused geolocation detail to the semantic model, keep facts at their source grains, and remove unused columns. Then check model size and visual query performance with the actual Power BI file.
