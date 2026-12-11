# Week 2: Hospitality Python Data Pipeline

## Overview
This module implements an end-to-end ETL (Extract, Transform, Load) data pipeline in Python for processing raw hospitality booking records into analytics-ready datasets.

## Architecture
The pipeline follows a modular three-stage ETL architecture implemented in `pipeline.py`:

```
[Raw Booking CSV / Source]
           |
           v
  1. Extract (HospitalityIngestor)
           |
           v
  2. Transform (clean_and_transform_bookings)
           |
           v
  3. Load (load_to_warehouse)
           |
           v
[Analytics Warehouse / Parquet Snapshot]
```

### Components
1. **`HospitalityIngestor`**
   - Handles data extraction from raw CSV files or external booking sources into a `pandas.DataFrame`.
   - Logs record counts and source metadata for observability.

2. **`clean_and_transform_bookings(df)`**
   - Deduplicates records by `booking_id` and removes entries with missing identifiers.
   - Standardizes date fields (`check_in_date`, `check_out_date`, `booking_date`).
   - Derives key hospitality metrics including `length_of_stay` and `total_revenue`, and appends a `processed_at` UTC timestamp.

3. **`load_to_warehouse(df, table_name, connection_uri=None)`**
   - Loads transformed booking records into the target analytics warehouse table (`fact_bookings`) when a `connection_uri` is provided, or writes a local Parquet snapshot for downstream analysis.

## Usage
```bash
python week2/pipeline.py
```
