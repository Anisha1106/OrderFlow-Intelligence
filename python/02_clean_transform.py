from pathlib import Path
import json
import time

import pandas as pd


# ============================================================
# CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_FILE = PROJECT_ROOT / "data" / "raw" / "sales_5000000.csv"

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = PROCESSED_DIR / "sales_clean.csv"

REPORT_DIR = PROJECT_ROOT / "data" / "profile"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

REPORT_FILE = REPORT_DIR / "cleaning_report.json"

CHUNK_SIZE = 100_000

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


INTEGER_COLUMNS = [
    "Order_ID",
    "Units_Sold",
]


FLOAT_COLUMNS = [
    "Unit_Price",
    "Unit_Cost",
    "Total_Revenue",
    "Total_Cost",
    "Total_Profit",
]


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def print_section(title):
    print()
    print("=" * 70)
    print(title)
    print("=" * 70)


def normalize_columns(df):
    """
    Convert source column names such as:
        Item Type
        Sales Channel
        Order ID

    into:
        Item_Type
        Sales_Channel
        Order_ID
    """

    df.columns = (
        df.columns
        .str.strip()
        .str.replace(" ", "_", regex=False)
    )

    return df


def normalize_strings(df):
    """
    Remove leading/trailing whitespace and
    normalize repeated whitespace.
    """

    for column in STRING_COLUMNS:
        df[column] = (
            df[column]
            .astype("string")
            .str.strip()
            .str.replace(r"\s+", " ", regex=True)
        )

    return df


def validate_columns(df):
    actual_columns = list(df.columns)

    if actual_columns != EXPECTED_COLUMNS:

        missing = [
            column
            for column in EXPECTED_COLUMNS
            if column not in actual_columns
        ]

        unexpected = [
            column
            for column in actual_columns
            if column not in EXPECTED_COLUMNS
        ]

        raise ValueError(
            f"Invalid schema.\n"
            f"Missing columns: {missing}\n"
            f"Unexpected columns: {unexpected}"
        )


def validate_nulls(df, chunk_number):

    null_counts = df.isna().sum()

    total_nulls = int(null_counts.sum())

    if total_nulls > 0:

        problems = {
            column: int(count)
            for column, count in null_counts.items()
            if count > 0
        }

        raise ValueError(
            f"NULL values detected in chunk {chunk_number}: "
            f"{problems}"
        )


def validate_numeric_values(df, chunk_number):

    checks = {
        "Units_Sold <= 0":
            (df["Units_Sold"] <= 0),

        "Unit_Price <= 0":
            (df["Unit_Price"] <= 0),

        "Unit_Cost <= 0":
            (df["Unit_Cost"] <= 0),

        "Unit_Cost > Unit_Price":
            (df["Unit_Cost"] > df["Unit_Price"]),

        "Total_Revenue < 0":
            (df["Total_Revenue"] < 0),

        "Total_Cost < 0":
            (df["Total_Cost"] < 0),
    }

    problems = {
        name: int(condition.sum())
        for name, condition in checks.items()
        if condition.any()
    }

    if problems:
        raise ValueError(
            f"Invalid numeric values in chunk "
            f"{chunk_number}: {problems}"
        )


def validate_dates(df, chunk_number):

    invalid_dates = (
        df["Ship_Date"] < df["Order_Date"]
    )

    count = int(invalid_dates.sum())

    if count > 0:
        raise ValueError(
            f"{count} rows have Ship_Date "
            f"before Order_Date in chunk {chunk_number}."
        )


def validate_business_rules(df, chunk_number):

    expected_revenue = (
        df["Units_Sold"] *
        df["Unit_Price"]
    )

    revenue_difference = (
        df["Total_Revenue"] -
        expected_revenue
    )

    revenue_errors = (
        revenue_difference.abs() > TOLERANCE
    )

    expected_cost = (
        df["Units_Sold"] *
        df["Unit_Cost"]
    )

    cost_difference = (
        df["Total_Cost"] -
        expected_cost
    )

    cost_errors = (
        cost_difference.abs() > TOLERANCE
    )

    expected_profit = (
        df["Total_Revenue"] -
        df["Total_Cost"]
    )

    profit_difference = (
        df["Total_Profit"] -
        expected_profit
    )

    profit_errors = (
        profit_difference.abs() > TOLERANCE
    )

    errors = {
        "Revenue": int(revenue_errors.sum()),
        "Cost": int(cost_errors.sum()),
        "Profit": int(profit_errors.sum()),
    }

    errors = {
        name: count
        for name, count in errors.items()
        if count > 0
    }

    if errors:
        raise ValueError(
            f"Business rule violations in chunk "
            f"{chunk_number}: {errors}"
        )


# ============================================================
# INITIAL CHECK
# ============================================================

print_section("PYTHON DATA CLEANING")

if not RAW_FILE.exists():
    raise FileNotFoundError(
        f"Raw CSV not found:\n{RAW_FILE}"
    )


if OUTPUT_FILE.exists():
    OUTPUT_FILE.unlink()


start_time = time.time()


# ============================================================
# GLOBAL METRICS
# ============================================================

raw_rows = 0
clean_rows = 0

chunks_processed = 0

duplicate_rows_removed = 0

null_rows = 0
invalid_numeric_rows = 0
invalid_date_rows = 0
business_rule_errors = 0

seen_order_ids = set()


# ============================================================
# PROCESS CSV IN CHUNKS
# ============================================================

print(f"Input:  {RAW_FILE}")
print(f"Output: {OUTPUT_FILE}")
print(f"Chunk size: {CHUNK_SIZE:,}")


for chunk in pd.read_csv(
    RAW_FILE,
    chunksize=CHUNK_SIZE,
):

    chunks_processed += 1
    raw_rows += len(chunk)

    print(
        f"Processing chunk {chunks_processed} "
        f"({raw_rows:,} raw rows)..."
    )

    # --------------------------------------------------------
    # 1. Normalize column names
    # --------------------------------------------------------

    chunk = normalize_columns(chunk)

    # --------------------------------------------------------
    # 2. Validate schema
    # --------------------------------------------------------

    validate_columns(chunk)

    # --------------------------------------------------------
    # 3. Normalize strings
    # --------------------------------------------------------

    chunk = normalize_strings(chunk)

    # --------------------------------------------------------
    # 4. Type conversion
    # --------------------------------------------------------

    for column in INTEGER_COLUMNS:
        chunk[column] = pd.to_numeric(
            chunk[column],
            errors="raise"
        ).astype("int64")

    for column in FLOAT_COLUMNS:
        chunk[column] = pd.to_numeric(
            chunk[column],
            errors="raise"
        ).astype("float64")

    for column in DATE_COLUMNS:
        chunk[column] = pd.to_datetime(
            chunk[column],
            errors="raise"
        )

    # --------------------------------------------------------
    # 5. NULL validation
    # --------------------------------------------------------

    validate_nulls(
        chunk,
        chunks_processed
    )

    # --------------------------------------------------------
    # 6. Numeric validation
    # --------------------------------------------------------

    validate_numeric_values(
        chunk,
        chunks_processed
    )

    # --------------------------------------------------------
    # 7. Date validation
    # --------------------------------------------------------

    validate_dates(
        chunk,
        chunks_processed
    )

    # --------------------------------------------------------
    # 8. Business rule validation
    # --------------------------------------------------------

    validate_business_rules(
        chunk,
        chunks_processed
    )

    # --------------------------------------------------------
    # 9. Remove exact duplicates inside chunk
    # --------------------------------------------------------

    before_duplicates = len(chunk)

    chunk = chunk.drop_duplicates(
        keep="first"
    )

    duplicate_rows_removed += (
        before_duplicates - len(chunk)
    )

    # --------------------------------------------------------
    # 10. Remove duplicates across chunks
    #
    # IMPORTANT:
    #
    # Source analysis proved that every Order_ID corresponds
    # to exactly one distinct row.
    #
    # Therefore repeated Order_ID values are exact duplicates.
    # --------------------------------------------------------

    already_seen = chunk["Order_ID"].isin(
        seen_order_ids
    )

    cross_chunk_duplicates = int(
        already_seen.sum()
    )

    duplicate_rows_removed += (
        cross_chunk_duplicates
    )

    chunk = chunk.loc[
        ~already_seen
    ].copy()

    # Update global Order_ID set
    seen_order_ids.update(
        chunk["Order_ID"].tolist()
    )

    # --------------------------------------------------------
    # 11. Write cleaned chunk
    # --------------------------------------------------------

    chunk.to_csv(
        OUTPUT_FILE,
        mode="a",
        index=False,
        header=not OUTPUT_FILE.exists()
    )

    clean_rows += len(chunk)


# ============================================================
# FINAL REPORT
# ============================================================

processing_time = time.time() - start_time

report = {
    "input_file": str(RAW_FILE),
    "output_file": str(OUTPUT_FILE),

    "raw_rows": raw_rows,
    "clean_rows": clean_rows,

    "rows_removed": duplicate_rows_removed,

    "chunks_processed": chunks_processed,

    "unique_order_ids_after_cleaning":
        len(seen_order_ids),

    "validation": {
        "null_rows": null_rows,
        "invalid_numeric_rows":
            invalid_numeric_rows,
        "invalid_date_rows":
            invalid_date_rows,
        "business_rule_errors":
            business_rule_errors,
    },

    "processing_time_seconds":
        round(processing_time, 2),
}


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
# SUMMARY
# ============================================================

print_section("CLEANING SUMMARY")

print(
    f"Raw rows:              {raw_rows:,}"
)

print(
    f"Clean rows:            {clean_rows:,}"
)

print(
    f"Rows removed:          {duplicate_rows_removed:,}"
)

print(
    f"Unique Order_IDs:      {len(seen_order_ids):,}"
)

print(
    f"Chunks processed:      {chunks_processed}"
)

print(
    f"Processing time:       {processing_time:.2f} seconds"
)

print()

print(
    f"Clean dataset saved to:\n"
    f"{OUTPUT_FILE}"
)

print()

print(
    f"Cleaning report saved to:\n"
    f"{REPORT_FILE}"
)