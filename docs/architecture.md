# OrderFlow Intelligence — Architecture

## Data flow

```mermaid
flowchart LR
    A[Olist source CSVs] --> B[Python profiling]
    B --> C[Python cleaning<br/>trim, blank handling, exact-row comparison]
    C --> D[Python pre-load validation]
    C --> E[Processed CSV tables]
    E --> F[PostgreSQL staging schema]
    F --> G[PostgreSQL dimensional loads]
    G --> H[dw dimensions]
    G --> I[FactOrders]
    G --> J[FactOrderItems]
    G --> K[FactPayments]
    G --> L[FactReviews]
    M[SQL data-quality checks] --> F
    M --> G
    H --> N[Power BI semantic model]
    I --> N
    J --> N
    K --> N
    L --> N
    N --> O[Sales Overview]
    N --> P[Delivery and Reviews]
    N --> Q[Product and Seller Details]
```

## Dimensional model

```mermaid
erDiagram
    DimDate ||--o{ FactOrders : purchase_date
    DimDate ||--o{ FactOrders : delivered_date_inactive
    DimDate ||--o{ FactOrderItems : order_date
    DimDate ||--o{ FactOrderItems : delivery_date_inactive
    DimDate ||--o{ FactPayments : order_date
    DimDate ||--o{ FactReviews : order_date
    DimCustomer ||--o{ FactOrders : customer
    DimCustomer ||--o{ FactOrderItems : customer
    DimCustomer ||--o{ FactPayments : customer
    DimCustomer ||--o{ FactReviews : customer
    DimSeller ||--o{ FactOrderItems : seller
    DimProduct ||--o{ FactOrderItems : product
```

## Fact grains

| Fact table | One row represents | Measures / attributes |
|---|---|---|
| `dw.fact_orders` | One order (`order_id`) | Order count, status, purchase and delivery timestamps |
| `dw.fact_order_items` | One order item (`order_id`, `order_item_id`) | Item price, freight, seller, product, order and delivery dates |
| `dw.fact_payments` | One payment sequence (`order_id`, `payment_sequential`) | Payment value, type, installments |
| `dw.fact_reviews` | One source review row | Review score, review timestamps; repeated review IDs are allowed |

## Modeling choices

- Exact duplicate rows are removed only after comparing all columns. Repeated `review_id`, `customer_unique_id`, ZIP prefix, or `order_id` in a child fact are not removed as if they were duplicate transactions.
- `customer_id` is unique per customer/order record in this Olist export. `customer_unique_id` links observed records to a repeat-customer identity.
- Product and seller names are absent. `product_id` and `seller_id` remain for joins, but should be hidden from casual browsing except on seller drill-through.
- Geolocation is staged and profiled. It is not loaded to the reporting star because ZIP prefixes contain many coordinate records and do not define a one-row ZIP dimension.
- Item revenue is `SUM(FactOrderItems[price])`; freight and payment values are separate measures.
- The order date is the active date role for item sales. Delivery date is inactive and used by `USERELATIONSHIP` when needed.
- Seller-state row security needs an explicit scope for order-level payment, delivery, and review facts; those facts do not carry a seller key.

## Runtime status

Python profiling, cleaning, and validation reports are generated. The PostgreSQL pipeline was executed on a temporary PostgreSQL 16.15 local-only cluster; all 34 SQL checks passed. The temporary cluster was stopped after verification. A persistent user endpoint and the Power BI Desktop PBIX build remain pending.
