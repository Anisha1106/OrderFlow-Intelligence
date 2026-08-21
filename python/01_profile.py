from pathlib import Path
from collections import Counter, defaultdict
import json
import time

import pandas as pd


# ============================================================
# CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_FILE = PROJECT_ROOT / "data" / "raw" / "sales_5000000.csv"

PROFILE_DIR = PROJECT_ROOT / "data" / "profile"
PROFILE_DIR.mkdir(parents=True, exist_ok=True)

REPORT_FILE = PROFILE_DIR / "profile_report.json"

CHUNK_SIZE = 100_000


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


NUMERIC_COLUMNS = [
    "Order_ID",
    "Units_Sold",
    "Unit_Price",
    "Unit_Cost",
    "Total_Revenue",
    "Total_Cost",
    "Total_Profit",
]


CATEGORICAL_COLUMNS = [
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
# HELPER FUNCTIONS
# ============================================================

def print_section(title):
    print()
    print("=" * 70)
    print(title)
    print("=" * 70)


def update_min(current, value):
    if pd.isna(value):
        return current

    if current is None:
        return value

    return min(current, value)


def update_max(current, value):
    if pd.isna(value):
        return current

    if current is None:
        return value

    return max(current, value)


# ============================================================
# INITIAL CHECKS
# ============================================================

print_section("DATASET PROFILE")

if not RAW_FILE.exists():
    raise FileNotFoundError(
        f"CSV file not found:\n{RAW_FILE}\n\n"
        "Place sales_5000000.csv inside data/raw/"
    )


file_size_bytes = RAW_FILE.stat().st_size
file_size_mb = file_size_bytes / (1024 ** 2)
file_size_gb = file_size_bytes / (1024 ** 3)

print(f"File: {RAW_FILE}")
print(f"Size: {file_size_mb:.2f} MB")
print(f"Size: {file_size_gb:.2f} GB")


# ============================================================
# PROFILE VARIABLES
# ============================================================

start_time = time.time()

row_count = 0
chunk_count = 0

column_names = None
dtype_info = None

null_counts = Counter()

unique_values = {
    column: set()
    for column in CATEGORICAL_COLUMNS
}

order_id_counts = Counter()

region_country = defaultdict(set)

numeric_min = {
    column: None
    for column in NUMERIC_COLUMNS
}

numeric_max = {
    column: None
    for column in NUMERIC_COLUMNS
}

date_min = {
    column: None
    for column in DATE_COLUMNS
}

date_max = {
    column: None
    for column in DATE_COLUMNS
}

invalid_ship_dates = 0

exact_duplicate_rows = 0

revenue_mismatch_count = 0
cost_mismatch_count = 0
profit_mismatch_count = 0

revenue_difference = 0.0
cost_difference = 0.0
profit_difference = 0.0


# ============================================================
# READ CSV IN CHUNKS
# ============================================================

print_section("READING DATA")

for chunk in pd.read_csv(
    RAW_FILE,
    chunksize=CHUNK_SIZE,
):

    # Normalize source column names
    chunk.columns = (
        chunk.columns
        .str.strip()
        .str.replace(" ", "_")
    )

    chunk_count += 1
    row_count += len(chunk)

    print(
        f"Processing chunk {chunk_count} "
        f"({row_count:,} rows processed)..."
    )

    # --------------------------------------------------------
    # Columns
    # --------------------------------------------------------

    if column_names is None:
        column_names = list(chunk.columns)

        dtype_info = {
            column: str(dtype)
            for column, dtype in chunk.dtypes.items()
        }

    # --------------------------------------------------------
    # NULL counts
    # --------------------------------------------------------

    chunk_nulls = chunk.isna().sum()

    for column, count in chunk_nulls.items():
        null_counts[column] += int(count)

    # --------------------------------------------------------
    # Categorical unique values
    # --------------------------------------------------------

    for column in CATEGORICAL_COLUMNS:
        unique_values[column].update(
            chunk[column].dropna().unique()
        )

    # --------------------------------------------------------
    # Order_ID duplicates / frequency
    # --------------------------------------------------------

    order_id_counts.update(
        chunk["Order_ID"].dropna().astype("int64")
    )

    # --------------------------------------------------------
    # Region -> Country consistency
    # --------------------------------------------------------

    for region, country in zip(
        chunk["Region"],
        chunk["Country"]
    ):
        if pd.notna(region) and pd.notna(country):
            region_country[region].add(country)

    # --------------------------------------------------------
    # Numeric min/max
    # --------------------------------------------------------

    for column in NUMERIC_COLUMNS:
        column_min = chunk[column].min()
        column_max = chunk[column].max()

        numeric_min[column] = update_min(
            numeric_min[column],
            column_min
        )

        numeric_max[column] = update_max(
            numeric_max[column],
            column_max
        )

    # --------------------------------------------------------
    # Dates
    # --------------------------------------------------------

    for column in DATE_COLUMNS:

        dates = pd.to_datetime(
            chunk[column],
            errors="coerce"
        )

        current_min = dates.min()
        current_max = dates.max()

        date_min[column] = update_min(
            date_min[column],
            current_min
        )

        date_max[column] = update_max(
            date_max[column],
            current_max
        )

    # --------------------------------------------------------
    # Ship date validation
    # --------------------------------------------------------

    order_dates = pd.to_datetime(
        chunk["Order_Date"],
        errors="coerce"
    )

    ship_dates = pd.to_datetime(
        chunk["Ship_Date"],
        errors="coerce"
    )

    invalid_ship_dates += int(
        (ship_dates < order_dates).sum()
    )

    # --------------------------------------------------------
    # Revenue reconciliation
    # --------------------------------------------------------

    expected_revenue = (
        chunk["Units_Sold"] *
        chunk["Unit_Price"]
    )

    revenue_diff = (
        chunk["Total_Revenue"] -
        expected_revenue
    )

    revenue_mismatch_count += int(
        (~revenue_diff.abs().le(0.01)).sum()
    )

    revenue_difference += float(
        revenue_diff.abs().sum()
    )

    # --------------------------------------------------------
    # Cost reconciliation
    # --------------------------------------------------------

    expected_cost = (
        chunk["Units_Sold"] *
        chunk["Unit_Cost"]
    )

    cost_diff = (
        chunk["Total_Cost"] -
        expected_cost
    )

    cost_mismatch_count += int(
        (~cost_diff.abs().le(0.01)).sum()
    )

    cost_difference += float(
        cost_diff.abs().sum()
    )

    # --------------------------------------------------------
    # Profit reconciliation
    # --------------------------------------------------------

    expected_profit = (
        chunk["Total_Revenue"] -
        chunk["Total_Cost"]
    )

    profit_diff = (
        chunk["Total_Profit"] -
        expected_profit
    )

    profit_mismatch_count += int(
        (~profit_diff.abs().le(0.01)).sum()
    )

    profit_difference += float(
        profit_diff.abs().sum()
    )

    # --------------------------------------------------------
    # Exact duplicates inside each chunk
    # --------------------------------------------------------

    exact_duplicate_rows += int(
        chunk.duplicated().sum()
    )


# ============================================================
# ORDER_ID ANALYSIS
# ============================================================

duplicate_order_ids = {
    str(order_id): count
    for order_id, count in order_id_counts.items()
    if count > 1
}

number_of_unique_order_ids = len(order_id_counts)

number_of_duplicate_order_ids = len(
    duplicate_order_ids
)


# ============================================================
# REGION / COUNTRY ANALYSIS
# ============================================================

region_country_report = {
    region: sorted(list(countries))
    for region, countries in region_country.items()
}


# ============================================================
# BUILD REPORT
# ============================================================

report = {
    "file": {
        "path": str(RAW_FILE),
        "size_bytes": file_size_bytes,
        "size_mb": round(file_size_mb, 2),
        "size_gb": round(file_size_gb, 3),
    },

    "dataset": {
        "row_count": row_count,
        "column_count": len(column_names),
        "columns": column_names,
        "chunks_processed": chunk_count,
        "chunk_size": CHUNK_SIZE,
    },

    "data_types": dtype_info,

    "null_counts": dict(null_counts),

    "categorical_unique_counts": {
        column: len(values)
        for column, values in unique_values.items()
    },

    "categorical_values": {
        column: sorted(map(str, values))
        for column, values in unique_values.items()
    },

    "order_id_analysis": {
        "unique_order_ids": number_of_unique_order_ids,
        "duplicate_order_ids": number_of_duplicate_order_ids,
        "sample_duplicate_order_ids": dict(
            list(duplicate_order_ids.items())[:20]
        ),
    },

    "numeric_ranges": {
        column: {
            "min": numeric_min[column],
            "max": numeric_max[column],
        }
        for column in NUMERIC_COLUMNS
    },

    "date_ranges": {
        column: {
            "min": (
                str(date_min[column].date())
                if date_min[column] is not None
                else None
            ),
            "max": (
                str(date_max[column].date())
                if date_max[column] is not None
                else None
            ),
        }
        for column in DATE_COLUMNS
    },

    "business_rules": {
        "ship_date_before_order_date": invalid_ship_dates,

        "revenue_mismatch_count": revenue_mismatch_count,
        "revenue_total_absolute_difference": round(
            revenue_difference,
            2
        ),

        "cost_mismatch_count": cost_mismatch_count,
        "cost_total_absolute_difference": round(
            cost_difference,
            2
        ),

        "profit_mismatch_count": profit_mismatch_count,
        "profit_total_absolute_difference": round(
            profit_difference,
            2
        ),
    },

    "region_country_mapping": region_country_report,

    "exact_duplicates_detected_within_chunks":
        exact_duplicate_rows,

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
        indent=4,
        default=str
    )


# ============================================================
# CONSOLE SUMMARY
# ============================================================

print_section("PROFILE SUMMARY")

print(f"Rows:                 {row_count:,}")
print(f"Columns:              {len(column_names)}")
print(f"Chunks:               {chunk_count}")
print(f"Unique Order_IDs:     {number_of_unique_order_ids:,}")
print(
    f"Duplicate Order_IDs:  "
    f"{number_of_duplicate_order_ids:,}"
)

print()

print("NULL COUNTS:")

for column, count in null_counts.items():
    print(f"  {column}: {count:,}")

print()

print("DATE RANGES:")

for column in DATE_COLUMNS:
    print(
        f"  {column}: "
        f"{date_min[column]} -> {date_max[column]}"
    )

print()

print("BUSINESS RULES:")

print(
    f"  Ship Date < Order Date: "
    f"{invalid_ship_dates:,}"
)

print(
    f"  Revenue mismatches: "
    f"{revenue_mismatch_count:,}"
)

print(
    f"  Cost mismatches: "
    f"{cost_mismatch_count:,}"
)

print(
    f"  Profit mismatches: "
    f"{profit_mismatch_count:,}"
)

print()
print()

print("CATEGORICAL COLUMNS:")

for column in CATEGORICAL_COLUMNS:
    print(
        f"  {column}: "
        f"{len(unique_values[column])} unique values"
    )

print()

print("NUMERIC RANGES:")

for column in NUMERIC_COLUMNS:
    print(
        f"  {column}: "
        f"{numeric_min[column]} -> {numeric_max[column]}"
    )

print()

print("REGION -> COUNTRY:")

for region, countries in region_country_report.items():
    print(
        f"  {region}: "
        f"{len(countries)} countries"
    )
    
print(
    f"Report saved to:\n"
    f"{REPORT_FILE}"
)

print()

print(
    f"Processing time: "
    f"{time.time() - start_time:.2f} seconds"
)