from pathlib import Path
import json
import time

import pandas as pd


# ============================================================
# CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "sales_clean.csv"
)

REPORT_DIR = (
    PROJECT_ROOT
    / "data"
    / "profile"
)

REPORT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

REPORT_FILE = (
    REPORT_DIR
    / "validation_report.json"
)

CHUNK_SIZE = 100_000

EXPECTED_ROW_COUNT = 2_097_152

TOLERANCE = 0.01


# ============================================================
# EXPECTED SCHEMA
# ============================================================

EXPECTED_COLUMNS = [
    "Region",
    "Country",
    "Item_Type",
    "Sales_Channel",
    "Order_Priority",
    "Order_Date",
    "Order_ID",
    "Ship_Date",
    "Units_Sold",
    "Unit_Price",
    "Unit_Cost",
    "Total_Revenue",
    "Total_Cost",
    "Total_Profit",
]


STRING_COLUMNS = [
    "Region",
    "Country",
    "Item_Type",
    "Sales_Channel",
    "Order_Priority",
]


DATE_COLUMNS = [
    "Order_Date",
    "Ship_Date",
]


# ============================================================
# VALIDATION METRICS
# ============================================================

row_count = 0
chunk_count = 0

null_counts = {
    column: 0
    for column in EXPECTED_COLUMNS
}

duplicate_order_ids = 0

invalid_ship_dates = 0

invalid_quantities = 0
invalid_unit_prices = 0
invalid_unit_costs = 0
invalid_cost_price_relationships = 0

revenue_mismatches = 0
cost_mismatches = 0
profit_mismatches = 0

geography_inconsistencies = 0

order_ids = set()

country_regions = {}


# ============================================================
# START
# ============================================================

start_time = time.time()

print("=" * 70)
print("DATA QUALITY VALIDATION")
print("=" * 70)

print(f"Input file: {INPUT_FILE}")

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"Clean dataset not found:\n{INPUT_FILE}"
    )


# ============================================================
# READ CLEAN DATA IN CHUNKS
# ============================================================

for chunk in pd.read_csv(
    INPUT_FILE,
    chunksize=CHUNK_SIZE,
    parse_dates=DATE_COLUMNS,
):

    chunk_count += 1
    row_count += len(chunk)

    print(
        f"Validating chunk {chunk_count} "
        f"({row_count:,} rows)..."
    )

    # --------------------------------------------------------
    # 1. Schema validation
    # --------------------------------------------------------

    actual_columns = list(chunk.columns)

    if actual_columns != EXPECTED_COLUMNS:

        raise ValueError(
            "Invalid schema.\n"
            f"Expected: {EXPECTED_COLUMNS}\n"
            f"Actual:   {actual_columns}"
        )

    # --------------------------------------------------------
    # 2. NULL validation
    # --------------------------------------------------------

    chunk_nulls = chunk.isna().sum()

    for column, count in chunk_nulls.items():

        null_counts[column] += int(count)

    # --------------------------------------------------------
    # 3. Duplicate Order_ID validation
    # --------------------------------------------------------

    for order_id in chunk["Order_ID"]:

        if order_id in order_ids:
            duplicate_order_ids += 1
        else:
            order_ids.add(order_id)

    # --------------------------------------------------------
    # 4. Date validation
    # --------------------------------------------------------

    invalid_ship_dates += int(
        (
            chunk["Ship_Date"]
            < chunk["Order_Date"]
        ).sum()
    )

    # --------------------------------------------------------
    # 5. Quantity validation
    # --------------------------------------------------------

    invalid_quantities += int(
        (chunk["Units_Sold"] <= 0).sum()
    )

    # --------------------------------------------------------
    # 6. Unit price validation
    # --------------------------------------------------------

    invalid_unit_prices += int(
        (chunk["Unit_Price"] <= 0).sum()
    )

    # --------------------------------------------------------
    # 7. Unit cost validation
    # --------------------------------------------------------

    invalid_unit_costs += int(
        (chunk["Unit_Cost"] <= 0).sum()
    )

    # --------------------------------------------------------
    # 8. Cost <= Price validation
    # --------------------------------------------------------

    invalid_cost_price_relationships += int(
        (
            chunk["Unit_Cost"]
            > chunk["Unit_Price"]
        ).sum()
    )

    # --------------------------------------------------------
    # 9. Revenue reconciliation
    # --------------------------------------------------------

    expected_revenue = (
        chunk["Units_Sold"]
        * chunk["Unit_Price"]
    )

    revenue_mismatches += int(
        (
            (
                chunk["Total_Revenue"]
                - expected_revenue
            ).abs()
            > TOLERANCE
        ).sum()
    )

    # --------------------------------------------------------
    # 10. Cost reconciliation
    # --------------------------------------------------------

    expected_cost = (
        chunk["Units_Sold"]
        * chunk["Unit_Cost"]
    )

    cost_mismatches += int(
        (
            (
                chunk["Total_Cost"]
                - expected_cost
            ).abs()
            > TOLERANCE
        ).sum()
    )

    # --------------------------------------------------------
    # 11. Profit reconciliation
    # --------------------------------------------------------

    expected_profit = (
        chunk["Total_Revenue"]
        - chunk["Total_Cost"]
    )

    profit_mismatches += int(
        (
            (
                chunk["Total_Profit"]
                - expected_profit
            ).abs()
            > TOLERANCE
        ).sum()
    )

    # --------------------------------------------------------
    # 12. Geography consistency
    # --------------------------------------------------------

    geography_pairs = (
        chunk[
            ["Country", "Region"]
        ]
        .drop_duplicates()
    )

    for row in geography_pairs.itertuples(
        index=False
    ):

        country = row.Country
        region = row.Region

        if country in country_regions:

            if country_regions[country] != region:
                geography_inconsistencies += 1

        else:

            country_regions[country] = region


# ============================================================
# FINAL CHECKS
# ============================================================

total_nulls = sum(
    null_counts.values()
)

unique_order_ids = len(order_ids)

row_count_pass = (
    row_count == EXPECTED_ROW_COUNT
)

null_check_pass = (
    total_nulls == 0
)

duplicate_check_pass = (
    duplicate_order_ids == 0
)

date_check_pass = (
    invalid_ship_dates == 0
)

quantity_check_pass = (
    invalid_quantities == 0
)

unit_price_check_pass = (
    invalid_unit_prices == 0
)

unit_cost_check_pass = (
    invalid_unit_costs == 0
)

cost_price_check_pass = (
    invalid_cost_price_relationships == 0
)

revenue_check_pass = (
    revenue_mismatches == 0
)

cost_check_pass = (
    cost_mismatches == 0
)

profit_check_pass = (
    profit_mismatches == 0
)

geography_check_pass = (
    geography_inconsistencies == 0
)


all_checks_pass = all([
    row_count_pass,
    null_check_pass,
    duplicate_check_pass,
    date_check_pass,
    quantity_check_pass,
    unit_price_check_pass,
    unit_cost_check_pass,
    cost_price_check_pass,
    revenue_check_pass,
    cost_check_pass,
    profit_check_pass,
    geography_check_pass,
])


# ============================================================
# REPORT
# ============================================================

report = {

    "dataset": {
        "file": str(INPUT_FILE),
        "row_count": row_count,
        "unique_order_ids": unique_order_ids,
        "chunks_processed": chunk_count,
    },

    "checks": {

        "row_count": {
            "status": "PASS"
            if row_count_pass
            else "FAIL",
            "actual": row_count,
            "expected": EXPECTED_ROW_COUNT,
        },

        "null_check": {
            "status": "PASS"
            if null_check_pass
            else "FAIL",
            "total_nulls": total_nulls,
            "by_column": null_counts,
        },

        "duplicate_check": {
            "status": "PASS"
            if duplicate_check_pass
            else "FAIL",
            "duplicate_order_ids":
                duplicate_order_ids,
        },

        "date_check": {
            "status": "PASS"
            if date_check_pass
            else "FAIL",
            "invalid_ship_dates":
                invalid_ship_dates,
        },

        "quantity_check": {
            "status": "PASS"
            if quantity_check_pass
            else "FAIL",
            "invalid_quantities":
                invalid_quantities,
        },

        "unit_price_check": {
            "status": "PASS"
            if unit_price_check_pass
            else "FAIL",
            "invalid_unit_prices":
                invalid_unit_prices,
        },

        "unit_cost_check": {
            "status": "PASS"
            if unit_cost_check_pass
            else "FAIL",
            "invalid_unit_costs":
                invalid_unit_costs,
        },

        "cost_price_check": {
            "status": "PASS"
            if cost_price_check_pass
            else "FAIL",
            "invalid_relationships":
                invalid_cost_price_relationships,
        },

        "revenue_reconciliation": {
            "status": "PASS"
            if revenue_check_pass
            else "FAIL",
            "mismatches":
                revenue_mismatches,
        },

        "cost_reconciliation": {
            "status": "PASS"
            if cost_check_pass
            else "FAIL",
            "mismatches":
                cost_mismatches,
        },

        "profit_reconciliation": {
            "status": "PASS"
            if profit_check_pass
            else "FAIL",
            "mismatches":
                profit_mismatches,
        },

        "geography_consistency": {
            "status": "PASS"
            if geography_check_pass
            else "FAIL",
            "inconsistencies":
                geography_inconsistencies,
            "unique_countries":
                len(country_regions),
        },
    },

    "final_status": (
        "PASS"
        if all_checks_pass
        else "FAIL"
    ),

    "processing_time_seconds": round(
        time.time() - start_time,
        2
    ),
}


# ============================================================
# SAVE REPORT
# ============================================================

with open(
    REPORT_FILE,
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        report,
        file,
        indent=4
    )


# ============================================================
# CONSOLE OUTPUT
# ============================================================

print()
print("=" * 70)
print("VALIDATION RESULTS")
print("=" * 70)


def print_status(name, passed):
    status = "PASS" if passed else "FAIL"
    print(f"{name:<35} {status}")


print_status(
    "Row count",
    row_count_pass
)

print_status(
    "NULL check",
    null_check_pass
)

print_status(
    "Duplicate check",
    duplicate_check_pass
)

print_status(
    "Date validation",
    date_check_pass
)

print_status(
    "Quantity validation",
    quantity_check_pass
)

print_status(
    "Unit price validation",
    unit_price_check_pass
)

print_status(
    "Unit cost validation",
    unit_cost_check_pass
)

print_status(
    "Cost <= Price",
    cost_price_check_pass
)

print_status(
    "Revenue reconciliation",
    revenue_check_pass
)

print_status(
    "Cost reconciliation",
    cost_check_pass
)

print_status(
    "Profit reconciliation",
    profit_check_pass
)

print_status(
    "Geography consistency",
    geography_check_pass
)

print()
print("=" * 70)

print(
    f"FINAL STATUS: "
    f"{'PASS' if all_checks_pass else 'FAIL'}"
)

print("=" * 70)

print()
print(
    f"Rows:             {row_count:,}"
)

print(
    f"Unique Order_IDs: {unique_order_ids:,}"
)

print(
    f"Countries:        {len(country_regions):,}"
)

print(
    f"Processing time:  "
    f"{time.time() - start_time:.2f} seconds"
)

print()
print(
    f"Validation report saved to:\n"
    f"{REPORT_FILE}"
)