"""SYNTHETIC (artificial) e-commerce data banata hai. Ye real company ka data NAHI hai."""
import numpy as np
import pandas as pd

from .config import RAW

SEED = 42  # same seed = har baar same data

# (Category, Subcategory, [(Product, selling price INR)], cost as % of price)
CATALOG = [
    ("Electronics", "Mobiles", [("Smartphone A1", 12999), ("Smartphone Pro X", 29999), ("Feature Phone", 1499)], .86),
    ("Electronics", "Laptops", [("Laptop 14 i3", 36999), ("Laptop 15 i5", 54999), ("Gaming Laptop", 79999)], .88),
    ("Electronics", "Accessories", [("Wireless Earbuds", 1999), ("Power Bank", 1299), ("USB Cable", 299)], .65),
    ("Fashion", "Men", [("Men T-Shirt", 499), ("Men Jeans", 1299), ("Men Jacket", 2499)], .58),
    ("Fashion", "Women", [("Women Kurti", 899), ("Saree", 1899), ("Women Top", 599)], .55),
    ("Fashion", "Footwear", [("Running Shoes", 2199), ("Sandals", 799), ("Formal Shoes", 1799)], .62),
    ("Home & Kitchen", "Appliances", [("Mixer Grinder", 3299), ("Air Fryer", 5999), ("Electric Kettle", 999)], .74),
    ("Home & Kitchen", "Cookware", [("Non-stick Pan", 849), ("Pressure Cooker", 1999), ("Knife Set", 649)], .68),
    ("Home & Kitchen", "Furniture", [("Office Chair", 6499), ("Study Table", 4999), ("Bookshelf", 3499)], .76),
    ("Beauty", "Skincare", [("Face Wash", 249), ("Sunscreen", 449), ("Moisturiser", 399)], .50),
    ("Beauty", "Grooming", [("Trimmer", 1199), ("Hair Dryer", 1499), ("Perfume", 999)], .57),
    ("Books", "Education", [("SQL Guide", 549), ("Python Workbook", 649), ("Aptitude Book", 399)], .72),
    ("Sports", "Fitness", [("Yoga Mat", 699), ("Dumbbell Set", 2499), ("Skipping Rope", 199)], .63),
]
CITIES = {"Mumbai": "Maharashtra", "Delhi": "Delhi", "Bengaluru": "Karnataka", "Hyderabad": "Telangana",
          "Chennai": "Tamil Nadu", "Kolkata": "West Bengal", "Pune": "Maharashtra", "Ahmedabad": "Gujarat",
          "Jaipur": "Rajasthan", "Lucknow": "Uttar Pradesh"}
CITY_W = [.17, .16, .15, .11, .09, .09, .08, .06, .05, .04]


def main(n_orders: int = 20000, n_customers: int = 5000) -> None:
    rng = np.random.default_rng(SEED)
    products = []
    for cat, sub, items, ratio in CATALOG:
        for name, price in items:
            products.append((f"P{len(products) + 1:03d}", name, cat, sub, price, round(price * ratio, 2)))

    # Sasta product zyada bikta hai
    pw = np.array([1 / p[4] ** 0.45 for p in products])
    pw /= pw.sum()

    cust_ids = [f"C{i:05d}" for i in range(1, n_customers + 1)]
    cities = rng.choice(list(CITIES), n_customers, p=CITY_W)
    segments = rng.choice(["Consumer", "Corporate", "Small Business"], n_customers, p=[.68, .2, .12])
    cust_w = rng.gamma(0.6, 1.0, n_customers)  # kuch customers bahut zyada order karte hain
    cust_w /= cust_w.sum()

    days = pd.date_range("2024-01-01", "2026-11-30")
    dw = np.ones(len(days))
    dw[days.month.isin([10, 11])] = 1.6          # festive season
    dw *= np.linspace(0.85, 1.25, len(days))     # business growth
    dates = np.sort(rng.choice(days.to_numpy(), n_orders, p=dw / dw.sum()))

    rows = []
    for i, d in enumerate(pd.to_datetime(dates), start=1):
        c = rng.choice(n_customers, p=cust_w)
        city = str(cities[c])
        status = rng.choice(["Delivered", "Cancelled", "Returned"], p=[.88, .07, .05])
        payment = rng.choice(["UPI", "Credit Card", "Debit Card", "Cash on Delivery", "Net Banking"],
                             p=[.42, .2, .14, .18, .06])
        n_lines = rng.choice([1, 2, 3], p=[.65, .25, .10])
        for j in rng.choice(len(products), n_lines, replace=False, p=pw):
            pid, name, cat, sub, price, cost = products[j]
            qty = int(rng.choice([1, 2, 3, 4], p=[.7, .18, .08, .04]))
            probs = [.25, .2, .2, .15, .12, .08] if d.month in (10, 11) else [.45, .2, .15, .1, .07, .03]
            disc = float(rng.choice([0, .05, .10, .15, .20, .30], p=probs))
            revenue = round(qty * price * (1 - disc), 2)
            rows.append([f"ORD{i:06d}", cust_ids[c], d.strftime("%Y-%m-%d"), pid, name, cat, sub, qty,
                         price, disc, cost, revenue, round(revenue - qty * cost, 2), payment, city,
                         CITIES[city], str(segments[c]), status])

    cols = ["order_id", "customer_id", "order_date", "product_id", "product_name", "category",
            "subcategory", "quantity", "unit_price", "discount", "cost_price", "revenue", "profit",
            "payment_method", "city", "state", "customer_segment", "order_status"]
    df = pd.DataFrame(rows, columns=cols)

    # ---- Jaan-bujhkar gandagi daalo taaki cleaning practice real lage ----
    def pick(frac):
        return rng.choice(df.index, int(len(df) * frac), replace=False)

    for col, frac in [("payment_method", .02), ("city", .01), ("discount", .01), ("unit_price", .005)]:
        df.loc[pick(frac), col] = np.nan
    idx = pick(.03)
    df.loc[idx, "category"] = "  " + df.loc[idx, "category"].str.upper() + " "
    idx = pick(.05)
    df.loc[idx, "order_date"] = pd.to_datetime(df.loc[idx, "order_date"]).dt.strftime("%d/%m/%Y")
    df.loc[pick(.003), "quantity"] = -1
    df = pd.concat([df, df.sample(frac=.01, random_state=SEED)], ignore_index=True)

    RAW.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(RAW, index=False)
    print(f"[1/3] Synthetic raw data: {len(df):,} rows, {df.order_id.nunique():,} orders")


if __name__ == "__main__":
    main()
