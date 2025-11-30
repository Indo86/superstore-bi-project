import pandas as pd
import numpy as np
from pathlib import Path
from sqlalchemy import create_engine
from config import DATA_RAW_PATH, DATA_PROCESSED_DIR, SQLITE_PATH

def load_raw():
    try:
        # coba baca sebagai UTF-8
        df = pd.read_csv(DATA_RAW_PATH, encoding="utf-8")
    except UnicodeDecodeError:
        # kalau gagal, fallback ke encoding Windows/Latin-1
        df = pd.read_csv(DATA_RAW_PATH, encoding="latin1")
    return df


def clean_and_enrich(df: pd.DataFrame) -> pd.DataFrame:
    # parse tanggal
    df["Order Date"] = pd.to_datetime(df["Order Date"])
    df["Ship Date"] = pd.to_datetime(df["Ship Date"])

    # kolom waktu
    df["OrderYear"] = df["Order Date"].dt.year
    df["OrderQuarter"] = df["Order Date"].dt.to_period("Q").astype(str)
    df["OrderMonth"] = df["Order Date"].dt.month
    df["OrderMonthName"] = df["Order Date"].dt.strftime("%b")

    # profit margin
    df["ProfitMargin"] = df["Profit"] / df["Sales"]
    return df

def build_dimensions(df: pd.DataFrame):
    # DimDate
    dim_date = (
        df[["Order Date","OrderYear","OrderQuarter","OrderMonth","OrderMonthName"]]
        .drop_duplicates()
        .reset_index(drop=True)
    )
    dim_date.insert(0, "DateKey", dim_date.index + 1)

    # DimCustomer
    dim_customer = (
        df[["Customer ID","Customer Name","Segment"]]
        .drop_duplicates()
        .reset_index(drop=True)
    )
    dim_customer.insert(0, "CustomerKey", dim_customer.index + 1)

    # DimProduct
    dim_product = (
        df[["Product ID","Product Name","Category","Sub-Category"]]
        .drop_duplicates()
        .reset_index(drop=True)
    )
    dim_product.insert(0, "ProductKey", dim_product.index + 1)

    # DimRegion
    dim_region = (
        df[["Country","Region","State","City","Postal Code"]]
        .drop_duplicates()
        .reset_index(drop=True)
    )
    dim_region.insert(0, "RegionKey", dim_region.index + 1)

    return dim_date, dim_customer, dim_product, dim_region

def build_fact(df, dim_date, dim_customer, dim_product, dim_region):
    # join ke tiap dim untuk ambil surrogate key
    fact = df.merge(
        dim_date[["DateKey","Order Date"]],
        on="Order Date",
        how="left"
    ).merge(
        dim_customer[["CustomerKey","Customer ID"]],
        on="Customer ID",
        how="left"
    ).merge(
        dim_product[["ProductKey","Product ID"]],
        on="Product ID",
        how="left"
    ).merge(
        dim_region[["RegionKey","Country","Region","State","City","Postal Code"]],
        on=["Country","Region","State","City","Postal Code"],
        how="left"
    )

    fact_table = fact[[
        "DateKey","CustomerKey","ProductKey","RegionKey",
        "Row ID","Order ID","Ship Date","Ship Mode",
        "Sales","Quantity","Discount","Profit","ProfitMargin"
    ]].rename(columns={
        "Row ID": "RowId",
    })

    fact_table.insert(0, "SalesKey", fact_table.index + 1)
    return fact_table

def save_to_csv(dim_date, dim_customer, dim_product, dim_region, fact_sales):
    Path(DATA_PROCESSED_DIR).mkdir(parents=True, exist_ok=True)
    dim_date.to_csv(f"{DATA_PROCESSED_DIR}/dim_date.csv", index=False)
    dim_customer.to_csv(f"{DATA_PROCESSED_DIR}/dim_customer.csv", index=False)
    dim_product.to_csv(f"{DATA_PROCESSED_DIR}/dim_product.csv", index=False)
    dim_region.to_csv(f"{DATA_PROCESSED_DIR}/dim_region.csv", index=False)
    fact_sales.to_csv(f"{DATA_PROCESSED_DIR}/fact_sales.csv", index=False)

def load_to_sqlite(dim_date, dim_customer, dim_product, dim_region, fact_sales):
    engine = create_engine(f"sqlite:///{SQLITE_PATH}")
    with engine.begin() as conn:
        dim_date.to_sql("DimDate", conn, if_exists="replace", index=False)
        dim_customer.to_sql("DimCustomer", conn, if_exists="replace", index=False)
        dim_product.to_sql("DimProduct", conn, if_exists="replace", index=False)
        dim_region.to_sql("DimRegion", conn, if_exists="replace", index=False)
        fact_sales.to_sql("FactSales", conn, if_exists="replace", index=False)

if __name__ == "__main__":
    df_raw = load_raw()
    df_clean = clean_and_enrich(df_raw)
    dim_date, dim_customer, dim_product, dim_region = build_dimensions(df_clean)
    fact_sales = build_fact(df_clean, dim_date, dim_customer, dim_product, dim_region)
    save_to_csv(dim_date, dim_customer, dim_product, dim_region, fact_sales)
    load_to_sqlite(dim_date, dim_customer, dim_product, dim_region, fact_sales)
    print("ETL selesai.")
