"""Shared data-loading helpers for the SpaceX Falcon 9 landing project.

Every notebook and the dashboard load their data through ``load_launches`` so
that the whole project stays on one dataset.

Resolution order:
    1. ``data/spacex_launches.csv`` - produced by ``01_data_collection.ipynb``.
    2. IBM's hosted reference snapshot (``dataset_part_2.csv``) as a fallback,
       so the repo works out of the box without running the API notebook.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
LOCAL_DATASET = ROOT / "data" / "spacex_launches.csv"
IBM_DATASET_URL = (
    "https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/"
    "IBM-DS0321EN-SkillsNetwork/datasets/dataset_part_2.csv"
)

# Columns every consumer of the dataset relies on.
REQUIRED_COLUMNS = ["FlightNumber", "PayloadMass", "Orbit", "LaunchSite", "Class"]


def load_launches(prefer_local: bool = True) -> pd.DataFrame:
    """Return the launch dataset (one row per Falcon 9 launch).

    The path/URL that was actually used is stored in ``df.attrs["source"]``.
    """
    source = LOCAL_DATASET if prefer_local and LOCAL_DATASET.exists() else IBM_DATASET_URL
    df = pd.read_csv(source)

    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"{source} is missing required columns: {missing}")

    if "Date" in df.columns:
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df["LaunchSite"] = df["LaunchSite"].str.strip()

    df.attrs["source"] = str(source)
    return df
