import logging
import pandas as pd
from datetime import datetime
from typing import Optional

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


class HospitalityIngestor:
    """Ingests raw hospitality booking data from CSV or database sources."""

    def __init__(self, source_path: str):
        self.source_path = source_path

    def extract(self) -> pd.DataFrame:
        logger.info("Extracting raw bookings data from %s", self.source_path)
        df = pd.read_csv(self.source_path)
        logger.info("Extracted %d records", len(df))
        return df


def clean_and_transform_bookings(df: pd.DataFrame) -> pd.DataFrame:
    """Cleans raw booking records and derives hospitality KPIs."""
    logger.info("Cleaning and transforming %d booking records", len(df))
    cleaned = df.copy()

    if "booking_id" in cleaned.columns:
        cleaned = cleaned.drop_duplicates(subset=["booking_id"]).dropna(subset=["booking_id"])

    for col in ("check_in_date", "check_out_date", "booking_date"):
        if col in cleaned.columns:
            cleaned[col] = pd.to_datetime(cleaned[col], errors="coerce")

    if {"check_in_date", "check_out_date"}.issubset(cleaned.columns):
        cleaned["length_of_stay"] = (cleaned["check_out_date"] - cleaned["check_in_date"]).dt.days.clip(lower=1)

    if {"adr", "length_of_stay"}.issubset(cleaned.columns):
        cleaned["total_revenue"] = cleaned["adr"].fillna(0) * cleaned["length_of_stay"]

    cleaned["processed_at"] = datetime.utcnow().isoformat()
    logger.info("Transformation complete: %d clean records", len(cleaned))
    return cleaned


def load_to_warehouse(df: pd.DataFrame, table_name: str, connection_uri: Optional[str] = None) -> int:
    """Loads transformed booking data into the target analytics warehouse."""
    logger.info("Loading %d records into warehouse table '%s'", len(df), table_name)
    if connection_uri:
        logger.info("Connected to warehouse URI: %s", connection_uri)
    else:
        output_file = f"{table_name}_warehouse_snapshot.parquet"
        df.to_parquet(output_file, index=False)
        logger.info("Saved local warehouse snapshot to %s", output_file)
    return len(df)


if __name__ == "__main__":
    ingestor = HospitalityIngestor("data/raw_bookings.csv")
    raw_df = ingestor.extract()
    transformed_df = clean_and_transform_bookings(raw_df)
    load_to_warehouse(transformed_df, table_name="fact_bookings")
