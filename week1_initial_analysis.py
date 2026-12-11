"""
Week 1: Initial Exploratory Data Analysis (Cleaning, Summary Stats, Visualization)
Loads collected hospitality data, cleans missing/duplicate values, computes
summary statistics, and generates exploratory visualizations.
"""

from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def load_data(csv_path: str = "data/raw/hospitality_raw.csv") -> pd.DataFrame:
    """Load hospitality dataset from CSV, or fallback to sample data if missing."""
    path = Path(csv_path)
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame([
        {"hotel_id": "H001", "hotel_name": "Grand Indore Palace", "city": "Indore", "room_rate_usd": 120.0, "occupancy_rate": 78.5, "rating": 4.5},
        {"hotel_id": "H002", "hotel_name": "Lakeview Residency", "city": "Bhopal", "room_rate_usd": 95.0, "occupancy_rate": 65.0, "rating": 4.2},
        {"hotel_id": "H003", "hotel_name": "Heritage Inn", "city": "Jaipur", "room_rate_usd": 145.0, "occupancy_rate": 84.0, "rating": 4.7},
    ])


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Remove duplicates, handle missing values, and add RevPAR metric."""
    cleaned = df.drop_duplicates(subset=["hotel_id"]).copy()
    cleaned["room_rate_usd"] = cleaned["room_rate_usd"].fillna(cleaned["room_rate_usd"].median())
    cleaned["occupancy_rate"] = cleaned["occupancy_rate"].fillna(cleaned["occupancy_rate"].median())
    cleaned["rating"] = cleaned["rating"].fillna(cleaned["rating"].mean())
    cleaned["revpar_usd"] = cleaned["room_rate_usd"] * (cleaned["occupancy_rate"] / 100.0)
    return cleaned


def print_summary_stats(df: pd.DataFrame) -> None:
    """Print descriptive statistics and city-level averages."""
    print("=== Summary Statistics ===")
    print(df[["room_rate_usd", "occupancy_rate", "rating", "revpar_usd"]].describe().round(2))
    print("\n=== City-Level Averages ===")
    print(df.groupby("city")[["room_rate_usd", "occupancy_rate", "revpar_usd"]].mean().round(2))


def create_visualizations(df: pd.DataFrame, output_dir: str = "reports/figures") -> None:
    """Generate and save exploratory charts for hospitality metrics."""
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    sns.barplot(data=df, x="city", y="room_rate_usd", ax=axes[0], palette="viridis")
    axes[0].set_title("Average Room Rate (USD) by City")
    axes[0].set_ylabel("Room Rate (USD)")

    sns.scatterplot(data=df, x="room_rate_usd", y="occupancy_rate", hue="city", size="rating", ax=axes[1])
    axes[1].set_title("Room Rate vs. Occupancy Rate")
    axes[1].set_xlabel("Room Rate (USD)")
    axes[1].set_ylabel("Occupancy Rate (%)")

    plt.tight_layout()
    fig.savefig(out_path / "week1_hospitality_eda.png", dpi=150)
    plt.close(fig)


def main() -> None:
    raw_df = load_data()
    clean_df = clean_data(raw_df)
    print_summary_stats(clean_df)
    create_visualizations(clean_df)


if __name__ == "__main__":
    main()
