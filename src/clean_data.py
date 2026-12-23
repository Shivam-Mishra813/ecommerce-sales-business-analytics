"""Raw data clean karke MySQL aur Power BI ke liye CSV export karta hai."""
import pandas as pd

from .config import PROCESSED, RAW, REPORTS


def parse_dates(s: pd.Series) -> pd.Series:
    # Do formats hain. Dono ko alag parse karte hain taaki din/mahina ulta na ho.
    iso = pd.to_datetime(s, format="%Y-%m-%d", errors="coerce")
    dmy = pd.to_datetime(s, format="%d/%m/%Y", errors="coerce")
    return iso.fillna(dmy)


def clean(df: pd.DataFrame):
    log = [f"Raw rows: {len(df)}"]
    log.append("Missing values (raw):\n" + df.isna().sum()[lambda x: x > 0].to_string())

    # 1. Text standardise: extra space aur UPPERCASE hatao
    for c in df.select_dtypes(exclude="number").columns:
        df[c] = df[c].str.strip()
    df["category"] = df["category"].str.title()

    # 2. Data types
    df["order_date"] = parse_dates(df["order_date"])

    # 3. Duplicates (standardise ke BAAD, warna kuch chhoot jaate)
    before = len(df)
    df = df.drop_duplicates()
    log.append(f"Duplicates removed: {before - len(df)}")

    # 4. Missing values: jahan sahi value nikal sakti hai, wahan nikaalo
    df["unit_price"] = df["unit_price"].fillna(df.groupby("product_id")["unit_price"].transform("median"))
    known = df["quantity"] > 0
    calc_disc = (1 - df["revenue"] / (df["quantity"] * df["unit_price"])).round(2)
    df.loc[known, "discount"] = df.loc[known, "discount"].fillna(calc_disc[known])
    for col, key in [("city", "customer_id"), ("state", "customer_id"), ("payment_method", "order_id")]:
        df[col] = df[col].fillna(df.groupby(key)[col].transform("first")).fillna("Unknown")

    # 5. Invalid records hatao
    valid = (
        (df["quantity"] > 0) & (df["unit_price"] > 0) & (df["cost_price"] > 0)
        & df["discount"].between(0, 0.9) & df["order_date"].between("2024-01-01", "2026-11-30")
    )
    log.append(f"Invalid rows removed: {(~valid).sum()}")
    df = df[valid].copy()

    # 6. Calculated columns
    df["quantity"] = df["quantity"].astype(int)
    df["revenue"] = (df["quantity"] * df["unit_price"] * (1 - df["discount"])).round(2)
    df["cost"] = (df["quantity"] * df["cost_price"]).round(2)
    df["profit"] = (df["revenue"] - df["cost"]).round(2)

    log.append(f"Clean rows: {len(df)}")
    return df.sort_values(["order_date", "order_id"]), log


def export_tables(df: pd.DataFrame) -> None:
    """MySQL ke 4 normalised tables."""
    # City order ke saath bhi rehti hai, customer table mein pehli known city
    cust = (df.sort_values("city", key=lambda s: s.eq("Unknown"), kind="stable")
              .drop_duplicates("customer_id")[["customer_id", "customer_segment", "city", "state"]]
              .sort_values("customer_id"))
    prod = (df[["product_id", "product_name", "category", "subcategory", "unit_price", "cost_price"]]
              .drop_duplicates("product_id").sort_values("product_id"))
    orders = df[["order_id", "customer_id", "order_date", "payment_method", "order_status"]].drop_duplicates("order_id")
    details = df[["order_id", "product_id", "quantity", "unit_price", "discount", "cost_price",
                  "revenue", "cost", "profit"]]
    for name, table in [("customers", cust), ("products", prod), ("orders", orders), ("order_details", details)]:
        table.to_csv(PROCESSED / f"{name}.csv", index=False, date_format="%Y-%m-%d")


def main() -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(exist_ok=True)
    df, log = clean(pd.read_csv(RAW))
    df.to_csv(PROCESSED / "ecommerce_clean.csv", index=False, date_format="%Y-%m-%d")
    export_tables(df)
    (REPORTS / "cleaning_log.txt").write_text("\n".join(log), encoding="utf-8")
    print(f"[2/3] Cleaning done: {len(df):,} rows")


if __name__ == "__main__":
    main()
