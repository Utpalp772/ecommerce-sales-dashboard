import pandas as pd
import numpy as np
import os
import sys
from datetime import datetime, timedelta

# ─── Paths ───────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
OUTPUT_FILE = os.path.join(PROCESSED_DIR, "online_retail_cleaned.csv")

XLSX_PATH = os.path.join(RAW_DIR, "Online Retail.xlsx")
CSV_PATH = os.path.join(RAW_DIR, "data.csv")


def load_raw_data() -> pd.DataFrame:
    """Load the raw dataset from .xlsx or .csv in data/raw/."""
    if os.path.exists(XLSX_PATH):
        print(f"[INFO] Loading {XLSX_PATH} ...")
        df = pd.read_excel(XLSX_PATH, engine="openpyxl")
    elif os.path.exists(CSV_PATH):
        print(f"[INFO] Loading {CSV_PATH} ...")
        df = pd.read_csv(CSV_PATH, encoding="latin-1")
    else:
        print("[WARN] No dataset found in data/raw/. Generating synthetic demo data ...")
        df = _generate_demo_data()
    return df


def _generate_demo_data(n_rows: int = 50_000) -> pd.DataFrame:
    """Generate realistic synthetic Online Retail data for demo purposes."""
    np.random.seed(42)

    countries = (
        ["United Kingdom"] * 60
        + ["Germany"] * 8
        + ["France"] * 7
        + ["Spain"] * 5
        + ["Netherlands"] * 4
        + ["Belgium"] * 3
        + ["Australia"] * 3
        + ["Portugal"] * 2
        + ["Italy"] * 2
        + ["Japan"] * 2
        + ["Sweden"] * 1
        + ["Norway"] * 1
        + ["Switzerland"] * 1
        + ["USA"] * 1
    )

    products = [
        ("85123A", "WHITE HANGING HEART T-LIGHT HOLDER"),
        ("71053",  "WHITE METAL LANTERN"),
        ("84406B", "CREAM CUPID HEARTS COAT HANGER"),
        ("84029G", "KNITTED UNION FLAG HOT WATER BOTTLE"),
        ("84029E", "RED WOOLLY HOTTIE WHITE HEART."),
        ("22752",  "SET 7 BABUSHKA NESTING BOXES"),
        ("21730",  "GLASS STAR FROSTED T-LIGHT HOLDER"),
        ("22633",  "HAND WARMER UNION JACK"),
        ("22632",  "HAND WARMER RED POLKA DOT"),
        ("84879",  "ASSORTED COLOUR BIRD ORNAMENT"),
        ("22423",  "REGENCY CAKESTAND 3 TIER"),
        ("47566",  "PARTY BUNTING"),
        ("20725",  "LUNCH BAG RED RETROSPOT"),
        ("22383",  "LUNCH BAG SUKI DESIGN"),
        ("20727",  "LUNCH BAG BLACK SKULL."),
        ("22386",  "JUMBO BAG PINK POLKADOT"),
        ("22197",  "POPCORN HOLDER"),
        ("22960",  "JAM MAKING SET WITH JARS"),
        ("22090",  "PAPER BUNTING WHITE LACE"),
        ("22148",  "POCKET TORCH BABUSHKA"),
        ("20719",  "WOODLAND CHARLOTTE BAG"),
        ("22111",  "SCOTTIE DOG HOT WATER BOTTLE"),
        ("22835",  "HOT WATER BOTTLE I AM SO POORLY"),
        ("22326",  "ROUND SNACK BOXES SET OF4 WOODLAND"),
        ("22629",  "SPACEBOY LUNCH BOX"),
        ("22993",  "SET OF 4 PANTRY JELLY MOULDS"),
        ("23084",  "RABBIT NIGHT LIGHT"),
        ("23298",  "SPOTTY BUNTING"),
        ("23300",  "GARDENERS KNEELING PAD CUP OF TEA"),
        ("23355",  "HOT WATER BOTTLE KEEP CALM"),
    ]

    start_date = datetime(2010, 12, 1)
    end_date = datetime(2011, 12, 9)
    total_seconds = int((end_date - start_date).total_seconds())

    random_seconds = np.random.randint(0, total_seconds, size=n_rows)
    dates = [start_date + timedelta(seconds=int(s)) for s in sorted(random_seconds)]

    invoice_nums = np.random.randint(536365, 581600, size=n_rows)
    customer_ids = np.random.choice(
        list(range(12346, 18288)) + [np.nan] * 500, size=n_rows
    )

    prod_indices = np.random.randint(0, len(products), size=n_rows)
    stock_codes = [products[i][0] for i in prod_indices]
    descriptions = [products[i][1] for i in prod_indices]

    quantities = np.random.choice(
        list(range(1, 25)) + [-1, -2, -3],  # small % cancellations
        size=n_rows,
    )
    unit_prices = np.round(np.random.uniform(0.5, 35.0, size=n_rows), 2)
    # Inject a few invalid prices
    invalid_idx = np.random.choice(n_rows, size=int(n_rows * 0.01), replace=False)
    unit_prices[invalid_idx] = 0.0

    country_picks = np.random.choice(countries, size=n_rows)

    # Mark ~3% as cancellations with 'C' prefix
    cancel_idx = np.random.choice(n_rows, size=int(n_rows * 0.03), replace=False)
    invoice_strs = [str(inv) for inv in invoice_nums]
    for ci in cancel_idx:
        invoice_strs[ci] = "C" + invoice_strs[ci]
        quantities[ci] = -abs(quantities[ci])

    df = pd.DataFrame({
        "InvoiceNo": invoice_strs,
        "StockCode": stock_codes,
        "Description": descriptions,
        "Quantity": quantities,
        "InvoiceDate": dates,
        "UnitPrice": unit_prices,
        "CustomerID": customer_ids,
        "Country": country_picks,
    })
    return df


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Apply all cleaning steps to the raw DataFrame."""
    initial = len(df)
    print(f"[INFO] Raw rows: {initial:,}")

    # 1. Convert InvoiceNo to string for safe filtering
    df["InvoiceNo"] = df["InvoiceNo"].astype(str)

    # 2. Remove cancellations (InvoiceNo starting with 'C')
    mask_cancel = df["InvoiceNo"].str.startswith("C")
    df = df[~mask_cancel].copy()
    print(f"[INFO] Removed {mask_cancel.sum():,} cancellation rows")

    # 3. Remove rows with Quantity <= 0
    mask_qty = df["Quantity"] <= 0
    df = df[~mask_qty].copy()
    print(f"[INFO] Removed {mask_qty.sum():,} non-positive quantity rows")

    # 4. Remove rows with UnitPrice <= 0
    mask_price = df["UnitPrice"] <= 0
    df = df[~mask_price].copy()
    print(f"[INFO] Removed {mask_price.sum():,} invalid UnitPrice rows")

    # 5. Fill missing CustomerID with -1
    missing_cust = df["CustomerID"].isna().sum()
    df["CustomerID"] = df["CustomerID"].fillna(-1).astype(int)
    print(f"[INFO] Filled {missing_cust:,} missing CustomerIDs with -1")

    # 6. Parse InvoiceDate
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    df = df.dropna(subset=["InvoiceDate"])

    # 7. Compute TotalAmount
    df["TotalAmount"] = (df["Quantity"] * df["UnitPrice"]).round(2)

    final = len(df)
    print(f"[INFO] Cleaned rows: {final:,}  (removed {initial - final:,} total)")
    return df


def main():
    os.makedirs(PROCESSED_DIR, exist_ok=True)

    df = load_raw_data()
    df = clean(df)
    df.to_csv(OUTPUT_FILE, index=False)
    print(f"[SUCCESS] Saved cleaned data to {OUTPUT_FILE}")
    print(f"[INFO] Columns: {list(df.columns)}")
    print(f"[INFO] Shape: {df.shape}")


if __name__ == "__main__":
    main()
