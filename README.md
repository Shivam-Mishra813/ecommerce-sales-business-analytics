# E-Commerce Sales & Business Performance Analytics
> **Synthetic data** (seed 42). Kisi real company ka data nahi.

## Business Problem
Revenue dikhta hai, par ye saaf nahi ki profit kahan se aata hai, kaunse customers chhoot rahe hain aur discount ka asar kya hai.

## Objectives
Sales trends, product aur category performance, profitability, customer behaviour aur segmentation samajhna.

## Dataset
20,000 synthetic orders, Jan 2024 se Nov 2026. Fields: order, customer, date, product, category, subcategory,
quantity, price, discount, cost, revenue, profit, payment, city, state, segment, status.

## Tools
Python, Pandas, NumPy, Matplotlib, MySQL 8, Excel (openpyxl), Power BI, Power Query, DAX

## How to Run
1. Python 3.10+ install karein, ye folder VS Code mein kholein.
2. `python run_all.py` (RFM, Excel, insights, charts)
3. MySQL ke saath: `python run_all.py --mysql` (MySQL Server 8.0+ chalu hona chahiye)
4. Notebook: `notebooks/data_analysis.ipynb` > Run All
5. Dashboard: `powerbi/BUILD_GUIDE.md`

## Data Cleaning
Text aur date formats standardise, duplicates remove, missing values recover ya `Unknown`, invalid rows remove.
Log: `reports/cleaning_log.txt`

## SQL Analysis
`sql/database_schema.sql`, `business_queries.sql` (10 questions), `data_analysis.sql` (CASE, subquery, retention, RFM).
Joins, CTEs, RANK, DENSE_RANK, LAG, LEAD use hue hain.

## Metrics
| Metric | Formula (sirf Delivered) |
|---|---|
| Revenue | quantity x price x (1 - discount) |
| Profit | revenue - quantity x cost price |
| Total Orders / Customers | distinct count |
| AOV | revenue / orders |
| Profit Margin | profit / revenue |
| MoM Growth | (current - previous) / previous |
| Repeat Rate | 2+ orders wale / total customers |
| Retention | pichhle mahine ke wapas aaye / pichhle mahine ke customers |

## Customer Segmentation (RFM)
R, F, M ko 1-5 score (percent rank). Champions, Loyal, Potential Loyalists, New or Occasional, At Risk, Lost.
Recommendations: `reports/ecommerce_report.xlsx` > Segments.

## Power BI Dashboard
4 pages built: Executive Overview, Sales, Customers, Profitability. MySQL scripts are written but not yet run.

## Key Insights and Recommendations
[reports/business_insights.md](reports/business_insights.md)

## Charts (Python)
![Monthly](images/monthly_trend.png)
![Category](images/category_sales.png)
![Discount](images/discount_impact.png)

## Dashboard Screenshots


## Project Structure
data/ (raw, processed) | notebooks/ | src/ | sql/ | powerbi/ | reports/ | images/ | run_all.py

## Power BI Screenshots

![Page 1](images/dashboard_screenshots/page1.png)

![Page 2](images/dashboard_screenshots/page2.png)

![Page 3](images/dashboard_screenshots/page3.png)

![Page 4](images/dashboard_screenshots/page4.png)
