"""Business insights: har number data se calculate hota hai, haath se nahi likha."""
from .config import REPORTS
from .eda import analyse, load
from .rfm import compute, summarise


def main() -> None:
    df = load()
    r = analyse(df)
    rfm = compute(df)
    seg = summarise(rfm)
    d = df[df["order_status"] == "Delivered"]
    total = d["revenue"].sum()
    cat, prod, city, disc = r["category"], r["product"], r["city"], r["discount"]

    top = cat.iloc[0]
    best = cat.sort_values("profit", ascending=False).iloc[0]
    low = prod.head(10)
    low = low[low["margin_pct"] < 10]
    m = r["monthly"]["revenue"]
    festive = m[m.index.str[-2:].isin(["10", "11"])].mean()
    normal = m[~m.index.str[-2:].isin(["10", "11"])].mean()
    # 2026 mein December nahi hai, isliye dono saal ka Jan-Nov compare karte hain
    jn = d[d["order_date"].dt.month <= 11].groupby(d["order_date"].dt.year)["revenue"].sum()
    spend = d.groupby("customer_id")["revenue"].sum().sort_values(ascending=False)
    top10 = spend.head(len(spend) // 10).sum() / total
    orders = df.drop_duplicates("order_id")
    bad = orders["order_status"] != "Delivered"
    rate = bad.groupby(orders["payment_method"]).mean().drop("Unknown", errors="ignore") * 100
    repeat = r["kpis"].set_index("metric").loc["Repeat Customer Rate %", "value"]

    items = [
        (f"{top.name} ka revenue share {100*top.revenue/total:.1f}% hai, par margin sirf {top.margin_pct:.1f}%.",
         "Is category mein accessories ka cross-sell badhayein aur supplier cost negotiate karein."),
        (f"Sabse zyada profit {best.name} se aata hai (INR {best.profit:,.0f}, margin {best.margin_pct:.1f}%).",
         "Marketing budget ka bada hissa high margin categories par test karein."),
        (f"Top 10 revenue products mein low margin (<10%) wale: {', '.join(low.index)}.",
         "In par extra discount band karein aur warranty/accessory bundle bechein."),
        (f"0% discount par margin {disc.margin_pct.iloc[0]:.1f}%, {disc.index[-1]:.0%} discount par {disc.margin_pct.iloc[-1]:.1f}%.",
         "Discount par category wise upper limit lagayein."),
        (f"Top 3 cities ({', '.join(city.index[:3])}) ka revenue share {100*city.revenue.head(3).sum()/total:.1f}% hai.",
         "In cities mein delivery speed aur inventory ko priority dein."),
        (f"Oct-Nov ka average monthly revenue baaki mahinon se {100*(festive/normal-1):.0f}% zyada hai.",
         "September tak stock aur delivery capacity tayyar rakhein."),
        (f"Jan-Nov 2026 revenue, Jan-Nov 2025 ke mukable {100*(jn[2026]/jn[2025]-1):+.1f}% badla.",
         "Yearly target same-period comparison se set karein."),
        (f"Repeat customer rate {repeat:.1f}% hai; top 10% customers {100*top10:.1f}% revenue dete hain.",
         "VIP loyalty program banayein, kyunki kuch customers par nirbharta zyada hai."),
        (f"At Risk segment: {int(seg.loc['At Risk','customers'])} customers, revenue share {seg.loc['At Risk','revenue_share_pct']:.1f}%.",
         "High value At Risk customers par win-back campaign chalayein aur response measure karein."),
        (f"Cancelled/Returned orders {100*bad.mean():.1f}% hain; sabse zyada rate {rate.idxmax()} mein ({rate.max():.1f}%).",
         "Cancel aur return ke reasons record karein. Methods ke beech chhota fark random bhi ho sakta hai."),
    ]
    text = ["# Business Insights", "", "> Synthetic data par aadharit. Real business ke conclusions nahi hain.", ""]
    for i, (finding, action) in enumerate(items, 1):
        text += [f"### {i}. {finding}", f"**Recommendation:** {action}", ""]
    (REPORTS / "business_insights.md").write_text("\n".join(text), encoding="utf-8")
    print("Insights: reports/business_insights.md")


if __name__ == "__main__":
    main()
