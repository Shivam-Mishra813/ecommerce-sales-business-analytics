# Power BI Dashboard Banane Ke Steps (Windows, Power BI Desktop)

## Setup
1. `python run_all.py` chalayein.
2. Power BI Desktop kholein. `power_query.m` ke hisaab se DataFolder parameter aur 5 queries banayein. Close & Apply.
3. Model view mein relationships (single direction):
   - customers[customer_id] 1 -> * orders[customer_id]
   - orders[order_id] 1 -> * order_details[order_id]
   - products[product_id] 1 -> * order_details[product_id]
   - Date[Date] 1 -> * orders[order_date]
   - customers[customer_id] 1 -> 1 rfm[customer_id] (ye Both direction rahega)
4. `measures.dax` se Date table aur measures banayein. Date table ko "Mark as date table" karein.
5. Date[Month] ko "Sort by column" > Month No. Percent measures ka format Percentage.
6. View > Themes > Browse > `theme.json`.

## Slicers (har page par; View > Sync slicers)
Date[Date], products[category], customers[city], orders[payment_method], customers[customer_segment]

## Page 1: Executive Overview
- Cards: Total Revenue, Total Profit, Total Orders, Total Customers, AOV
- Line: Date[YearMonth] vs Total Revenue
- Clustered column: Date[Year] vs Total Revenue, Total Profit
- Bar: products[category] vs Total Revenue

## Page 2: Sales Performance
- Line: Date[YearMonth] vs Total Revenue; Column: Date[Year] vs Total Revenue
- Bar: category vs Total Revenue; Table: product_name, Total Revenue
- Bar: product_name vs Total Revenue (Filter: Top N = 10)
- Bar: city vs Total Revenue; Donut: payment_method vs Total Orders

## Page 3: Customer Analytics
- Cards: Repeat Customer Rate %; Line: YearMonth vs New Customers, Returning Customers
- Line: YearMonth vs Retention %
- Donut: rfm[segment] vs count of rfm[customer_id]
- Table: rfm[segment], average recency, average frequency, sum monetary
- Table: customer_id, Total Revenue, Total Orders (Top N = 10 by Total Revenue)
- Note: RFM poore data par bana hai, Date slicer se segment dobara calculate nahi hota.

## Page 4: Profitability
- Cards: Total Revenue, Total Profit, Profit Margin %
- Column: category vs Total Profit; Bar: product_name vs Total Profit
- Scatter: X Total Revenue, Y Profit Margin %, Details product_name
- Column: order_details[discount] vs Profit Margin % (discount ko "Don't summarize" karein)

## Check (bina kisi slicer ke)
Revenue 74,786,788 | Profit 13,160,325 | Orders 17,545 | Customers 3,431 | AOV 4,263 | Margin 17.6% | Repeat 77.4%

## Finish
`powerbi/ecommerce_dashboard.pbix` naam se save karein. Har page ka screenshot `images/dashboard_screenshots/` mein daalein.
