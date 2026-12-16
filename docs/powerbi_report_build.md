# OrderFlow Intelligence — Power BI Report Build Guide

## Report setup

Canvas: 16:9. Use a light neutral background, dark navy text, and one teal accent. Keep all page titles, slicers, KPI cards, and chart edges aligned to the same margins. Use a consistent currency format (BRL, R$) and explain that revenue means item price, excluding freight.

### Model relationships

In Model view, create one-to-many, single-direction relationships from dimensions to facts:

- `DimCustomer[customer_key]` → each fact table's `customer_key`.
- `DimDate[date_key]` → `FactOrders[purchase_date_key]` (active), with links to `delivered_date_key` and `estimated_date_key` inactive.
- `DimDate[date_key]` → `FactOrderItems[order_date_key]` (active), `delivery_date_key` inactive.
- `DimDate[date_key]` → `FactPayments[order_date_key]` (active).
- `DimDate[date_key]` → `FactReviews[order_date_key]` (active), `review_date_key` inactive.
- `DimSeller[seller_key]` → `FactOrderItems[seller_key]`.
- `DimProduct[product_key]` → `FactOrderItems[product_key]`.

Do not relate the fact tables directly. Hide surrogate keys and raw IDs from report view after checking relationships. Keep `seller_id` available for the seller drill-through page, but hide it from the overview pages. Set `DimDate[full_date]` as the date column and sort month/day names by their numeric columns.

## Page 1 — Sales Overview

**Business question:** How are item sales changing over time, and which product categories contribute most?

**Slicers:** Order year, order month, seller state, product category. Put them in one aligned row below the title.

**Top KPI row, left to right:** Revenue; Orders; Average Order Value; Revenue YoY %.

**Main charts:**

1. Line chart: `DimDate[full_date]` on X axis, `[Revenue]` on Y axis. Use month hierarchy or a month-year label; avoid month name alone across multiple years.
2. Horizontal bar: `DimProduct[category_english]` on Y axis, `[Revenue]` on X axis. Sort descending; show top 10 categories.
3. Bar chart: `DimSeller[state]` on axis, `[Revenue]` on values. This uses the seller state through item rows.

**Interactions:** Category selection filters the line and state chart. Use Edit interactions to prevent an unnecessary chart from filtering the KPI cards if it makes the page hard to read.

## Page 2 — Delivery and Reviews

**Business question:** How reliably are orders delivered, and what scores do customers give?

**Slicers:** Purchase year, customer state, order status.

**KPI row:** Late Delivery %; Average Delivery Days; Average Review Score; Delivered Orders With Estimate.

**Main charts:**

1. Line chart: purchase month and `[Late Delivery %]`.
2. Bar chart: `DimCustomer[state]` and `[Average Delivery Days]`.
3. Column chart: `FactReviews[review_score]` and count of review rows. Label it “Review records by score”; do not label it “orders by score,” because review rows can repeat an order.
4. Scatter or bar chart: Average Review Score by customer state. Use a minimum review count filter if sparse groups make the view misleading; choose and document the threshold after seeing the distribution.

Use `[Revenue by Delivery Date]` on a separate visual only when the business question is revenue recognized by delivery date. That measure activates the inactive item delivery-date relationship.

## Page 3 — Product and Seller Details

**Business question:** Which categories and sellers drive item revenue and freight?

**Slicers:** Order year, seller state, product category.

**KPI row:** Revenue; Freight Value; Orders With Items; Average Order Value.

**Main visuals:**

1. Matrix: category, seller state, seller ID; values `[Revenue]`, `[Freight Value]`, `[Seller Revenue Rank]`.
2. Bar chart: top 10 sellers by `[Revenue]`, sorted descending.
3. Conditional formatted table for category and seller state with revenue, contribution %, and rank.

Olist does not provide product names or seller names. Product detail can only be shown at category level; individual sellers are identified by seller ID. Do not invent names.

## Drill-through

### Seller detail

1. Add a new page named `Seller Detail`.
2. In the Visualizations pane, expand **Drill-through** and add `DimSeller[seller_id]` to **Add drill-through fields here**.
3. Turn on **Keep all filters**.
4. Add a back button using **Insert > Buttons > Back**.
5. Add cards for Revenue, Freight Value, and Orders With Items; add a date trend and a table of product categories.
6. From the seller table/bar on Page 3, right-click a seller ID and choose **Drill through > Seller Detail**.

### Category detail

Repeat the steps on a `Category Detail` page using `DimProduct[category_english]`. Include the category revenue trend, seller-state breakdown, and item count. This is category drill-through, not individual product drill-through, because product names are absent.

## Custom tooltip page

1. Add a new page named `Category Tooltip`.
2. Select the page canvas. In **Format page > Canvas settings**, set **Page type** to **Tooltip** and turn **Tooltip** on under **Page information**.
3. Add small cards for Revenue, Category Revenue Contribution %, Orders With Items, and Freight Value.
4. In the page's **Tooltip fields**, add `DimProduct[category_english]`.
5. Select the category bar visual on Page 1. In **Format visual > General > Tooltips**, set **Type** to **Report page** and choose `Category Tooltip`.
6. Hover a category bar and confirm the tooltip follows that category and the date/state slicers.

Do not put review or payment totals on the seller-state tooltip until the seller-state security policy has been implemented and verified.

## Conditional formatting

1. Select the category/seller matrix.
2. In the Values well, open the menu beside `[Revenue]` and choose **Conditional formatting > Data bars**. Keep the bar color consistent with the accent color.
3. For `[Late Delivery %]`, use **Conditional formatting > Background color > Rules**. Set lower values green and higher values red after inspecting the observed distribution. Keep the numeric percentage visible so color is not the only signal.
4. For `[Average Review Score]`, use a 1–5 color scale; keep the score and review count visible together.
5. Use **Format painter** or copy/paste formatting to keep matching visuals consistent across pages.

## Verification before publishing

- Compare Revenue, Freight Value, Payment Value, order counts, and fact row counts with the matching source-grain SQL queries and `09_data_quality_checks.sql`.
- Check Revenue by order date against the SQL sum of `FactOrderItems.price` grouped by `order_date_key`.
- Check Revenue by delivery date against the same sum grouped by `delivery_date_key`, excluding rows with a null delivery key.
- Check Orders against `COUNT(*)` from `dw.FactOrders`; check Average Order Value as revenue divided by distinct item orders, not by payment rows.
- Check average review score against `AVG(review_score)` in `dw.FactReviews`.
- Click every slicer, tooltip, drill-through action, and conditional format. Confirm totals do not add across different fact grains.
- Seller-state RLS is not complete yet. Until the role is implemented and tested, do not treat the seller-state filter as data security and do not publish sensitive data to external viewers.

## Build status

This guide is the report blueprint. The current macOS desktop inventory has no Power BI Desktop app, and the temporary PostgreSQL 16.15 pipeline and SQL checks have been run successfully, but there is no persistent reporting endpoint configured. No PBIX visual or metric has been represented as built or verified. Follow the steps above in Power BI Desktop after connecting to the persistent PostgreSQL instance; capture report screenshots only after the visuals show verified data.
