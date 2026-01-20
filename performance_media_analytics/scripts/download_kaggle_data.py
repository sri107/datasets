#!/usr/bin/env python3
"""
Download sample datasets from Kaggle for demonstration.

Usage:
    python scripts/download_kaggle_data.py

Prerequisites:
    1. Install kaggle: pip install kaggle
    2. Set up Kaggle API credentials:
       - Go to kaggle.com/account
       - Create new API token
       - Place kaggle.json in ~/.kaggle/
"""

import os
import sys
from pathlib import Path
from loguru import logger

# Check for kaggle module
try:
    import kaggle
    from kaggle.api.kaggle_api_extended import KaggleApi
    KAGGLE_AVAILABLE = True
except ImportError:
    KAGGLE_AVAILABLE = False
    logger.warning("kaggle module not installed. Run: pip install kaggle")


# Datasets to download
DATASETS = [
    # Google Analytics Sample
    {
        "name": "bigquery/google-analytics-sample",
        "description": "Google Analytics sample data for e-commerce",
        "files": ["ga_sessions_sample.csv"],
    },
    # Facebook Ads Performance
    {
        "name": "loveall/clicks-conversion-tracking",
        "description": "Click and conversion tracking data",
        "files": None,  # Download all files
    },
    # Alternative datasets if primary not available
    {
        "name": "mkechinov/ecommerce-events-history-in-cosmetics-shop",
        "description": "E-commerce events and conversion data",
        "files": None,
    },
]


def download_datasets():
    """Download datasets from Kaggle."""
    if not KAGGLE_AVAILABLE:
        logger.error("Kaggle module not available. Cannot download datasets.")
        generate_sample_data()
        return

    # Initialize Kaggle API
    try:
        api = KaggleApi()
        api.authenticate()
    except Exception as e:
        logger.error(f"Kaggle authentication failed: {e}")
        logger.info("Generating sample data instead...")
        generate_sample_data()
        return

    # Create data directory
    data_dir = Path(__file__).parent.parent / "data" / "kaggle"
    data_dir.mkdir(parents=True, exist_ok=True)

    # Download each dataset
    for dataset in DATASETS:
        name = dataset["name"]
        logger.info(f"Downloading {name}...")

        try:
            api.dataset_download_files(
                name,
                path=str(data_dir),
                unzip=True
            )
            logger.success(f"Downloaded: {name}")
        except Exception as e:
            logger.warning(f"Could not download {name}: {e}")
            continue

    logger.success(f"All available datasets downloaded to {data_dir}")


def generate_sample_data():
    """Generate sample data files if Kaggle download fails."""
    import csv
    import random
    from datetime import datetime, timedelta

    logger.info("Generating sample data files...")

    data_dir = Path(__file__).parent.parent / "data" / "kaggle"
    data_dir.mkdir(parents=True, exist_ok=True)

    # Generate Google Analytics sample
    ga_file = data_dir / "google_analytics_sample.csv"
    logger.info(f"Generating {ga_file}...")

    with open(ga_file, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "date", "session_id", "user_id", "channel", "source", "medium",
            "device_category", "country", "sessions", "pageviews",
            "session_duration", "bounced", "transactions", "revenue"
        ])

        channels = ["Organic Search", "Paid Search", "Social", "Direct", "Email"]
        devices = ["mobile", "desktop", "tablet"]

        for day in range(30):
            date = (datetime.now() - timedelta(days=30 - day)).strftime("%Y-%m-%d")
            for _ in range(100):  # 100 sessions per day
                channel = random.choice(channels)
                device = random.choice(devices)
                bounced = 1 if random.random() < 0.4 else 0
                transaction = 1 if random.random() < 0.03 and not bounced else 0

                writer.writerow([
                    date,
                    f"session_{random.randint(100000, 999999)}",
                    f"user_{random.randint(10000, 99999)}",
                    channel,
                    "google" if "Search" in channel else channel.lower(),
                    "cpc" if channel == "Paid Search" else "organic",
                    device,
                    "United States",
                    1,
                    random.randint(1, 10) if not bounced else 1,
                    random.randint(10, 600) if not bounced else random.randint(5, 30),
                    bounced,
                    transaction,
                    round(random.uniform(50, 200), 2) if transaction else 0,
                ])

    # Generate Facebook Ads sample
    fb_file = data_dir / "facebook_ads_sample.csv"
    logger.info(f"Generating {fb_file}...")

    with open(fb_file, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "date", "campaign_id", "campaign_name", "campaign_type", "platform",
            "impressions", "reach", "clicks", "cost", "conversions",
            "conversion_value", "ctr", "cpc", "cpa", "roas"
        ])

        campaigns = [
            ("camp_001", "Brand Search - Core", "brand", "google"),
            ("camp_002", "Non-Brand - Generic", "nonbrand", "google"),
            ("camp_003", "Shopping - All Products", "pla", "google"),
            ("camp_004", "Facebook - Prospecting", "social", "facebook"),
            ("camp_005", "Facebook - Retargeting", "remarketing", "facebook"),
        ]

        for day in range(30):
            date = (datetime.now() - timedelta(days=30 - day)).strftime("%Y-%m-%d")
            for camp_id, camp_name, camp_type, platform in campaigns:
                impressions = random.randint(10000, 50000)
                ctr = random.uniform(0.01, 0.05)
                clicks = int(impressions * ctr)
                cpc = random.uniform(0.3, 0.8)
                cost = round(clicks * cpc, 2)
                cvr = random.uniform(0.02, 0.04)
                conversions = int(clicks * cvr)
                conv_value = round(conversions * random.uniform(70, 100), 2)

                writer.writerow([
                    date, camp_id, camp_name, camp_type, platform,
                    impressions, int(impressions * 0.7), clicks, cost,
                    conversions, conv_value,
                    round(ctr * 100, 2), round(cpc, 2),
                    round(cost / conversions, 2) if conversions > 0 else 0,
                    round(conv_value / cost, 2) if cost > 0 else 0,
                ])

    logger.success(f"Sample data generated in {data_dir}")


def main():
    """Main entry point."""
    logger.info("Performance Media Analytics - Data Download Script")
    logger.info("=" * 50)

    download_datasets()

    logger.info("")
    logger.info("Data preparation complete!")
    logger.info("You can now start the agent suite with: ./scripts/start_all_agents.sh")


if __name__ == "__main__":
    main()
