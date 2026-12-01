"""Supabase cloud database helpers for the Nassau Candy dashboard."""

import math
import streamlit as st
import pandas as pd
from supabase import create_client

TABLE_NAME = "shipment_records"
BATCH_SIZE = 500


def is_configured() -> bool:
    """Return True when Supabase credentials are available in Streamlit secrets."""
    try:
        return bool(st.secrets.get("SUPABASE_URL") and st.secrets.get("SUPABASE_KEY"))
    except Exception:
        return False


@st.cache_resource
def get_supabase_client():
    """Create one reusable Supabase client using server-side Streamlit secrets."""
    if not is_configured():
        raise RuntimeError("Supabase is not configured. Add SUPABASE_URL and SUPABASE_KEY to Streamlit secrets.")
    return create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])


def _json_safe(value):
    """Convert pandas/numpy values into JSON-compatible Python values."""
    if value is None:
        return None
    if hasattr(value, "item"):
        value = value.item()
    if pd.isna(value):
        return None
    if hasattr(value, "isoformat"):
        return value.isoformat()
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def upload_dataframe(df: pd.DataFrame) -> int:
    """Upsert shipment rows into Supabase in small batches, keyed by Row ID."""
    if "Row ID" not in df.columns:
        raise ValueError("The uploaded CSV must contain a 'Row ID' column.")
    client = get_supabase_client()
    records = []
    for row in df.to_dict(orient="records"):
        safe_row = {str(k): _json_safe(v) for k, v in row.items()}
        row_id = safe_row.get("Row ID")
        if row_id is None:
            continue
        records.append({"row_id": int(row_id), "payload": safe_row})

    for start in range(0, len(records), BATCH_SIZE):
        batch = records[start:start + BATCH_SIZE]
        client.table(TABLE_NAME).upsert(batch, on_conflict="row_id", ignore_duplicates=True).execute()
    return len(records)


def fetch_dataframe() -> pd.DataFrame:
    """Fetch all stored shipment payloads using pagination."""
    client = get_supabase_client()
    all_rows = []
    start = 0
    while True:
        response = (
            client.table(TABLE_NAME)
            .select("row_id,payload")
            .order("row_id")
            .range(start, start + 999)
            .execute()
        )
        rows = response.data or []
        all_rows.extend(row.get("payload", {}) for row in rows)
        if len(rows) < 1000:
            break
        start += 1000
    if not all_rows:
        return pd.DataFrame()
    return pd.DataFrame(all_rows)
