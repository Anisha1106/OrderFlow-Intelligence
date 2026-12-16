# OrderFlow Intelligence — DAX Measure Definitions

In Power BI, rename the imported tables to the friendly aliases used below (for example, physical `dw.fact_order_items` to `FactOrderItems`). Column names remain PostgreSQL snake_case. These measures match the PostgreSQL model in `sql/05_create_dimensions.sql` and `sql/06_create_fact.sql`. Create them in Power BI after loading the four fact tables and dimensions.

## Business definitions

- **Revenue** is the sum of item `price` in `FactOrderItems`. It excludes freight and payment rows. Freight is a separate measure because the item and payment facts have different grains; adding them together would mix distinct business values.
- **Average order value** is item revenue divided by the number of distinct orders that have item rows in the current filter context.
- **Orders** is the count of rows in `FactOrders`, which is one row per order.
- **Late delivery rate** uses delivered orders that have an estimated delivery timestamp as the denominator. An order is late when its actual delivered timestamp is after its estimated timestamp.
- **Repeat customer rate** counts customer identities with more than one order in the current filter context. The context can include the selected date range.
- **Review score** is an average over review records. Repeated `review_id` rows remain separate records as they do in the source.

## Core measures

```DAX
Revenue =
SUM ( FactOrderItems[price] )
```

```DAX
Freight Value =
SUM ( FactOrderItems[freight_value] )
```

```DAX
Payment Value =
SUM ( FactPayments[payment_value] )
```

`Payment Value` is a cash/payment measure, not another revenue measure. Do not add it to `Revenue`.

```DAX
Orders =
SUM ( FactOrders[order_count] )
```

```DAX
Orders With Items =
DISTINCTCOUNT ( FactOrderItems[order_id] )
```

```DAX
Average Order Value =
DIVIDE ( [Revenue], [Orders With Items] )
```

## Time intelligence

The active date relationship for `FactOrderItems` is `DimDate[date_key]` to `FactOrderItems[order_date_key]`. Mark `DimDate` as the date table using `DimDate[full_date]` before using these measures.

```DAX
Revenue Previous Year =
CALCULATE (
    [Revenue],
    DATEADD ( DimDate[full_date], -1, YEAR )
)
```

```DAX
Revenue YoY % =
DIVIDE ( [Revenue] - [Revenue Previous Year], [Revenue Previous Year] )
```

```DAX
Revenue YTD =
TOTALYTD ( [Revenue], DimDate[full_date] )
```

```DAX
Revenue by Delivery Date =
CALCULATE (
    [Revenue],
    USERELATIONSHIP ( DimDate[date_key], FactOrderItems[delivery_date_key] )
)
```

`Revenue by Delivery Date` uses the inactive delivery-date relationship. Orders with no delivery date have a blank delivery key and are excluded from that date-based result.

## Contribution and ranking

```DAX
Category Revenue Contribution % =
DIVIDE (
    [Revenue],
    CALCULATE ( [Revenue], REMOVEFILTERS ( DimProduct[category_english] ) )
)
```

The denominator keeps date, seller, and other report filters while removing the category row filter.

```DAX
Category Revenue Rank =
RANKX (
    ALLSELECTED ( DimProduct[category_english] ),
    [Revenue],
    ,
    DESC,
    DENSE
)
```

```DAX
Seller Revenue Rank =
RANKX (
    ALLSELECTED ( DimSeller[seller_id] ),
    [Revenue],
    ,
    DESC,
    DENSE
)
```

The source has no human-readable product name, so the product performance rank is by translated category. Seller IDs are high-cardinality identifiers; use seller rank in a seller detail table and hide the raw ID from general report browsing where practical.

## Delivery measures

```DAX
Delivered Orders With Estimate =
CALCULATE (
    [Orders],
    FILTER (
        FactOrders,
        NOT ISBLANK ( FactOrders[delivered_timestamp] )
            && NOT ISBLANK ( FactOrders[estimated_delivery_timestamp] )
    )
)
```

```DAX
Late Delivered Orders =
CALCULATE (
    [Orders],
    FILTER (
        FactOrders,
        NOT ISBLANK ( FactOrders[delivered_timestamp] )
            && NOT ISBLANK ( FactOrders[estimated_delivery_timestamp] )
            && FactOrders[delivered_timestamp] > FactOrders[estimated_delivery_timestamp]
    )
)
```

```DAX
Late Delivery % =
DIVIDE ( [Late Delivered Orders], [Delivered Orders With Estimate] )
```

```DAX
Average Delivery Days =
AVERAGEX (
    FILTER (
        FactOrders,
        NOT ISBLANK ( FactOrders[delivered_timestamp] )
            && NOT ISBLANK ( FactOrders[purchase_timestamp] )
    ),
    DIVIDE (
        DATEDIFF ( FactOrders[purchase_timestamp], FactOrders[delivered_timestamp], MINUTE ),
        1440.0
    )
)
```

Average delivery days uses elapsed minutes divided by 1,440, so partial days are retained. Undelivered orders are excluded.

## Review and repeat customers

```DAX
Average Review Score =
AVERAGE ( FactReviews[review_score] )
```

```DAX
Customers With Orders =
COUNTROWS (
    FILTER (
        VALUES ( DimCustomer[customer_unique_id] ),
        CALCULATE ( DISTINCTCOUNT ( FactOrders[order_id] ) ) > 0
    )
)
```

```DAX
Repeat Customers =
COUNTROWS (
    FILTER (
        VALUES ( DimCustomer[customer_unique_id] ),
        CALCULATE ( DISTINCTCOUNT ( FactOrders[order_id] ) ) > 1
    )
)
```

```DAX
Repeat Customer % =
DIVIDE ( [Repeat Customers], [Customers With Orders] )
```

## Suggested formats

| Measures | Format |
|---|---|
| Revenue, Freight Value, Payment Value, Average Order Value | Currency, BRL (R$), 2 decimal places |
| Revenue YoY %, Category Revenue Contribution %, Late Delivery %, Repeat Customer % | Percentage, 1 decimal place |
| Average Delivery Days | Decimal number, 1 decimal place |
| Average Review Score | Decimal number, 1 decimal place |
| Orders, ranks | Whole number |

## Security scope to verify

Seller state filters `FactOrderItems` because item rows identify sellers. Payment and review rows have no seller key and therefore cannot be assigned to a seller state from source data alone. Under a seller-state role, do not expose unfiltered payment or review totals until a business rule for those order-level facts has been approved and implemented.

## Add these measures in Power BI Desktop

1. Open the OrderFlow report and switch to **Model view**. Confirm the SQL tables and relationships are loaded first.
2. In the **Data** pane, select the table where you want to store the measure (for example, `FactOrderItems` for revenue measures).
3. Select **Modeling > New measure**.
4. Replace the starter text in the formula bar with one measure definition from this document, starting at the measure name. Press **Enter**.
5. Select the new measure. In **Measure tools**, set its format from the suggested formats above.
6. Repeat for the remaining measures. Keep the measure with its main source fact: revenue/time-intelligence on `FactOrderItems`, delivery/order measures on `FactOrders`, review score on `FactReviews`, and repeat-customer measures on `DimCustomer`.
7. In **Model view**, select `DimDate` and choose **Table tools > Mark as date table > full_date**. Sort `month_name` by `month_number` and `day_of_week_name` by `day_of_week_number`.
8. Confirm the active relationship uses order date for item revenue and the delivery-date relationship is inactive. Test `Revenue by Delivery Date` in a card with a date slicer before using it on a page.

Power BI Desktop regional settings can use semicolons instead of commas as DAX argument separators. If a pasted formula reports a separator error, replace argument commas with the separator expected by that installation.
