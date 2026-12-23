"""Exploratory Data Analysis. Sales metrics sirf DELIVERED orders par."""
import matplotlib
import pandas as pd

from .config import IMAGES, PROCESSED, REPORTS


def load() -> pd.DataFrame:
    return pd.read_csv(PROCESSED / "ecommerce_clean.csv", parse_dates=["order_date"])


def analyse(df: pd.DataFrame) -> dict:
    d = df[df["order_status"] == "Delivered"].copy()
    d["year"] = d["order_date"].dt.year
    d["month"] = d["order_date"].dt.to_period("M").astype(str)

    revenue, profit = d["revenue"].sum(), d["profit"].sum()
    orders, customers = d["order_id"].nunique(), d["customer_id"].nunique()
    per_cust = d.groupby("customer_id")["order_id"].nunique()
    kpis = pd.DataFrame({
        "metric": ["Total Revenue", "Total Profit", "Total Orders", "Total Customers",
                   "Average Order Value", "Profit Margin %", "Repeat Customer Rate %"],
        "value": [revenue, profit, orders, customers, revenue / orders,
                  100 * profit / revenue, 100 * (per_cust > 1).mean()],
    }).round(2)

    def summary(col):
        g = d.groupby(col)[["revenue", "profit", "quantity"]].sum()
        g["margin_pct"] = 100 * g["profit"] / g["revenue"]
        return g.sort_values("revenue", ascending=False).round(2)

    monthly = d.groupby("month")[["revenue", "profit"]].sum().round(2)
    monthly["mom_growth_pct"] = (monthly["revenue"].pct_change() * 100).round(2)
    pattern = d.groupby("customer_id").agg(orders=("order_id", "nunique"), spend=("revenue", "sum"))

    return {
        "kpis": kpis,
        "monthly": monthly,
        "yearly": summary("year").sort_index(),
        "category": summary("category"),
        "product": summary("product_name"),
        "city": summary("city"),
        "payment": summary("payment_method"),
        "discount": summary("discount").sort_index(),
        "top_customers": pattern.sort_values("spend", ascending=False).head(10).round(2),
        "order_frequency": pattern["orders"].value_counts().sort_index().to_frame("customers"),
    }


def charts(r: dict) -> None:
    matplotlib.use("Agg")  # window khole bina PNG save
    import matplotlib.pyplot as plt

    IMAGES.mkdir(exist_ok=True)
    specs = [
        ("monthly_trend", r["monthly"][["revenue", "profit"]], "line", "Monthly Revenue & Profit (INR)"),
        ("category_sales", r["category"][["revenue", "profit"]], "bar", "Category: Revenue vs Profit (INR)"),
        ("top10_products", r["product"]["revenue"].head(10).iloc[::-1], "barh", "Top 10 Products by Revenue"),
        ("discount_impact", r["discount"]["margin_pct"], "bar", "Profit Margin % by Discount"),
    ]
    for name, data, kind, title in specs:
        ax = data.plot(kind=kind, figsize=(10, 5), title=title)
        ax.figure.tight_layout()
        ax.figure.savefig(IMAGES / f"{name}.png", dpi=120)
        plt.close(ax.figure)


def main() -> None:
    results = analyse(load())
    REPORTS.mkdir(exist_ok=True)
    text = "\n\n".join(f"=== {k.upper()} ===\n{v.to_string()}" for k, v in results.items())
    (REPORTS / "eda_summary.txt").write_text(text, encoding="utf-8")
    charts(results)
    print("[3/3] EDA done\n")
    print(results["kpis"].to_string(index=False, float_format=lambda x: f"{x:,.2f}"))


if __name__ == "__main__":
    main()
