"""RFM segmentation: Recency, Frequency, Monetary."""
import numpy as np
import pandas as pd

from .config import PROCESSED, REPORTS
from .eda import load

ACTIONS = {
    "Champions": "Early access aur loyalty rewards. Bhaari discount ki zaroorat test karke dekhein.",
    "Loyal Customers": "Cross-sell, combo offers, referral program.",
    "Potential Loyalists": "Agle order par chhota incentive, personalised recommendations.",
    "New or Occasional": "Welcome series aur doosra order karane wala offer.",
    "At Risk": "Win-back email aur limited time offer. High value wale pehle.",
    "Lost": "Sasta reactivation campaign. Zyada budget na lagayein.",
}


def compute(df: pd.DataFrame) -> pd.DataFrame:
    d = df[df["order_status"] == "Delivered"]
    snapshot = pd.Timestamp("2026-12-01")  # data ke aakhri mahine ke agle din
    t = d.groupby("customer_id").agg(last=("order_date", "max"), frequency=("order_id", "nunique"),
                                     monetary=("revenue", "sum"))
    t["recency"] = (snapshot - t.pop("last")).dt.days
    t["monetary"] = t["monetary"].round(2)

    def score(s, ascending=True):
        # SQL ke PERCENT_RANK jaisa: same value = same score
        pr = (s.rank(method="min", ascending=ascending) - 1) / (len(s) - 1)
        return np.minimum(5, 1 + np.floor(pr * 5)).astype(int)

    t["r"] = score(t["recency"], ascending=False)  # recent = high score
    t["f"] = score(t["frequency"])
    t["m"] = score(t["monetary"])
    r, f, m = t["r"], t["f"], t["m"]
    t["segment"] = np.select(
        [(r >= 4) & (f >= 4) & (m >= 4), (r >= 3) & (f >= 4), (r >= 3) & (f >= 2), r >= 3, (f >= 3) | (m >= 3)],
        list(ACTIONS)[:5], default="Lost")
    return t.reset_index()


def summarise(t: pd.DataFrame) -> pd.DataFrame:
    s = t.groupby("segment").agg(customers=("customer_id", "size"), avg_recency_days=("recency", "mean"),
                                 avg_orders=("frequency", "mean"), revenue=("monetary", "sum"))
    s["revenue_share_pct"] = 100 * s["revenue"] / s["revenue"].sum()
    s["action"] = s.index.map(ACTIONS)
    return s.sort_values("revenue", ascending=False).round(2)


def main() -> None:
    t = compute(load())
    t.to_csv(PROCESSED / "rfm.csv", index=False)
    s = summarise(t)
    REPORTS.mkdir(exist_ok=True)
    s.to_csv(REPORTS / "rfm_summary.csv")
    print(s.drop(columns="action").to_string())


if __name__ == "__main__":
    main()
