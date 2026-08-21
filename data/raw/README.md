\# Raw Dataset



This directory contains the raw source dataset used by the data engineering pipeline.



\## Source Dataset



The original dataset is:



```text

sales\_5000000.csv

```



Dataset characteristics:



| Property                 |     Value |

| ------------------------ | --------: |

| Rows                     | 5,000,000 |

| Columns                  |        14 |

| File size                |   \~596 MB |

| Unique `Order\_ID` values | 2,097,152 |



The raw dataset contains exact duplicate rows. During the Python profiling stage, repeated `Order\_ID` values were analyzed and confirmed to represent identical complete records rather than separate sales transactions.



The exact duplicates are removed during the Python cleaning stage.



\## Important



The original CSV file is \*\*not included in the GitHub repository\*\* because of its large file size (\~596 MB).



The file remains available locally during development and should be placed in this directory:



```text

data/raw/sales\_5000000.csv

```



The raw dataset is treated as \*\*immutable\*\* by the pipeline.



The Python pipeline does not modify the original CSV. Instead, it reads the raw dataset and generates a separate cleaned dataset.



\## Pipeline Flow



```text

sales\_5000000.csv

&#x20;       |

&#x20;       v

Python / Pandas

&#x20;       |

&#x20;       | Profiling

&#x20;       | Cleaning

&#x20;       | Transformation

&#x20;       | Validation

&#x20;       v

data/processed/sales\_clean.csv

```



\## Local Setup



To run the complete pipeline locally, obtain the original dataset separately and place it in:



```text

data/raw/sales\_5000000.csv

```



The expected filename and directory should remain unchanged because the Python scripts use this location as the raw input.



\## Repository Policy



The large raw dataset is excluded from GitHub.



The repository contains this `README.md` file instead so that the purpose and expected location of the raw data remain documented.



