"""
Week 1: Hospitality Data Collection (HTTP/API Fetch & Validation)
Fetches hospitality data via HTTP, validates schema and value ranges,
and saves validated records to CSV.
"""

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd
import requests

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

REQUIRED_COLUMNS = ["hotel_id", "hotel_name", "city", "room_rate_usd", "occupancy_rate", "rating"]


def fetch_hospitality_api(url: str, timeout: int = 10) -> Optional[List[Dict[str, Any]]]:
    """Fetch hospitality records from an HTTP/REST API endpoint."""
    try:
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()
        data = response.json()
        if isinstance(data, dict) and "results" in data:
            return data["results"]
        if isinstance(data, list):
            return data
        logger.warning("Unexpected JSON structure received from API.")
        return None
    except requests.exceptions.RequestException as exc:
        logger.error("HTTP request failed: %s", exc)
        return None


def validate_records(df: pd.DataFrame) -> pd.DataFrame:
    """Validate required columns, data types, and value ranges."""
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    df = df.copy()
    df["room_rate_usd"] = pd.to_numeric(df["room_rate_usd"], errors="coerce")
    df["occupancy_rate"] = pd.to_numeric(df["occupancy_rate"], errors="coerce")
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce")

    valid_mask = (
        df["hotel_id"].notna()
        & (df["room_rate_usd"] > 0)
        & (df["occupancy_rate"].between(0, 100))
        & (df["rating"].between(0, 5))
    )
    invalid_count = (~valid_mask).sum()
    if invalid_count > 0:
        logger.warning("Dropped %d invalid hospitality records.", invalid_count)
    return df[valid_mask].reset_index(drop=True)


def get_fallback_sample_data() -> List[Dict[str, Any]]:
    """Fallback sample dataset for offline testing."""
    return [
        {"hotel_id": "H001", "hotel_name": "Grand Indore Palace", "city": "Indore", "room_rate_usd": 120.0, "occupancy_rate": 78.5, "rating": 4.5},
        {"hotel_id": "H002", "hotel_name": "Lakeview Residency", "city": "Bhopal", "room_rate_usd": 95.0, "occupancy_rate": 65.0, "rating": 4.2},
        {"hotel_id": "H003", "hotel_name": "Heritage Inn", "city": "Jaipur", "room_rate_usd": 145.0, "occupancy_rate": 84.0, "rating": 4.7},
    ]


def main() -> None:
    api_url = "https://jsonplaceholder.typicode.com/posts"
    logger.info("Starting Week 1 hospitality data collection...")
    records = fetch_hospitality_api(api_url)

    if not records or not all(col in records[0] for col in REQUIRED_COLUMNS):
        logger.info("Using structured hospitality sample dataset for schema validation.")
        records = get_fallback_sample_data()

    raw_df = pd.DataFrame(records)
    validated_df = validate_records(raw_df)

    output_dir = Path("data/raw")
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / "hospitality_raw.csv"
    validated_df.to_csv(csv_path, index=False)
    logger.info("Saved %d validated records to %s", len(validated_df), csv_path)


if __name__ == "__main__":
    main()
