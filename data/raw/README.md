# Raw Dataset

This directory contains the raw source dataset used by the data engineering pipeline.

## Source Dataset

The original dataset is:

```text
sales_5000000.csv
```

### Dataset Characteristics

| Property | Value |
|---|---:|
| Rows | 5,000,000 |
| Columns | 14 |
| File size | ~596 MB |
| Unique `Order_ID` values | 2,097,152 |

The raw dataset contains exact duplicate rows.

During the Python profiling stage, repeated `Order_ID` values were analyzed and confirmed to represent identical complete records rather than separate sales transactions.

The exact duplicate records are removed during the Python cleaning stage.

## Important

The original CSV file is **not included in the GitHub repository** because of its large file size (~596 MB).

The file remains available locally during development and should be placed in:

```text
data/raw/sales_5000000.csv
```

The raw dataset is treated as **immutable** by the pipeline.

The Python pipeline does not modify the original CSV. Instead, it reads the raw dataset and generates a separate cleaned dataset.

## Pipeline Flow

```text
sales_5000000.csv
        |
        v
Python / Pandas
        |
        +-- Profiling
        +-- Cleaning
        +-- Transformation
        +-- Validation
        |
        v
data/processed/sales_clean.csv
```

## Local Setup

To run the complete pipeline locally, obtain the original dataset separately and place it in:

```text
data/raw/sales_5000000.csv
```

The expected filename and directory should remain unchanged because the Python scripts use this location as the raw input.

## Repository Policy

The large raw dataset is excluded from GitHub.

This `README.md` is included instead so that the purpose and expected location of the raw data remain documented.
