"""A1: clean orders_raw.csv into orders_clean.csv (pandas)."""
import pandas as pd

RAW_FILE = "orders_raw.csv"
STORES_FILE = "dark_stores.csv"
CLEAN_FILE = "orders_clean.csv"


def clean(raw, stores):
    df = raw.drop_duplicates().copy()                       # exact duplicate rows
    df = df[df["customer_id"] != "test_01"].copy()          # test records
    df = df.drop(columns=["city"]).merge(stores, on="store_id", how="left")
    cols = ["order_id", "customer_id", "store_id", "city", "cluster", "order_ts",
            "category", "items", "order_value_inr", "distance_km",
            "delivery_minutes", "status"]
    return df[cols].sort_values("order_ts").reset_index(drop=True)


def reconciliation(raw, clean_df):
    dedup = raw.drop_duplicates()
    return pd.DataFrame([
        ("Raw rows", len(raw)),
        ("Exact duplicate rows removed", len(raw) - len(dedup)),
        ("Test records removed (customer_id = test_01)",
         int((dedup["customer_id"] == "test_01").sum())),
        ("Rows after cleaning", len(clean_df)),
        ("Cancelled", int((clean_df["status"] == "cancelled").sum())),
        ("Delivered", int((clean_df["status"] == "delivered").sum())),
    ], columns=["step", "rows"])


if __name__ == "__main__":
    raw = pd.read_csv(RAW_FILE)
    stores = pd.read_csv(STORES_FILE)
    clean_df = clean(raw, stores)
    clean_df.to_csv(CLEAN_FILE, index=False)
    print(reconciliation(raw, clean_df).to_string(index=False))
    print("City values after merge:", sorted(clean_df["city"].unique()))
    print("Clusters:", clean_df["cluster"].nunique())
    print(f"Wrote {CLEAN_FILE}: {len(clean_df)} rows")
