# E-Commerce Sales & Business Performance Analytics

An end-to-end data analytics project that studies sales, profitability and customer behaviour using Python, Excel and Power BI.

> **Note:** The dataset is **synthetic** (generated with a fixed random seed). It does not belong to any real company, and the findings describe this dataset only.

## Business Problem

Revenue alone does not show where profit comes from, which customers are slipping away, or how discounts affect margin.

## Objectives

- Track revenue, profit and order trends over time.
- Compare category, product and city performance.
- Segment customers by purchasing behaviour.
- Measure the effect of discounts on profitability.

## Dataset

- 20,000 orders from January 2024 to November 2026.
- 29,337 raw line items, 28,960 after cleaning.
- Fields: order, customer, order date, product, category, subcategory, quantity, unit price, discount, cost price, revenue, profit, payment method, city, state, customer segment and order status.

## Tools

Python, Pandas, NumPy, Matplotlib, Excel (openpyxl), Power BI, DAX, SQL (MySQL scripts)

## Data Cleaning

- Standardised text and mixed date formats.
- Removed duplicate records.
- Recovered missing values where possible, otherwise marked them `Unknown`.
- Removed invalid rows.
- Created revenue, cost and profit columns.

## Key Metrics

Sales metrics include **delivered orders only**.

| Metric | Value |
|---|---|
| Total Revenue | ₹7.48 Cr |
| Total Profit | ₹1.32 Cr |
| Profit Margin | 17.6% |
| Total Orders | 17,545 |
| Total Customers | 3,431 |
| Average Order Value | ₹4,263 |
| Repeat Customer Rate | 77.44% |

## Customer Segmentation (RFM)

Customers are scored from 1 to 5 on Recency, Frequency and Monetary value, then grouped into six segments.

| Segment | Customers | Revenue Share | Recommended Action |
|---|---|---|---|
| Champions | 721 | 52.1% | Loyalty rewards and early access |
| At Risk | 559 | 18.0% | Targeted win-back campaigns |
| Loyal Customers | 458 | 14.5% | Cross-selling and referrals |
| Potential Loyalists | 667 | 11.8% | Personalised offers |
| Lost | 814 | 2.3% | Low-cost reactivation |
| New or Occasional | 212 | 1.3% | Encourage a second order |

## Key Insights

1. Electronics brings about 53% of revenue but has a margin of only 7.5%.
2. Fashion earns the highest profit among all categories.
3. Orders with a 30% discount lose money (−9.4% margin).
4. Sales peak in October and November.
5. Mumbai, Delhi and Bengaluru are the top cities by revenue.
6. UPI is the most used payment method (about 42% of delivered orders).
7. Champions generate more than half of the revenue.

## Recommendations

- Set discount limits by category and avoid loss-making discount levels.
- Bundle high-margin accessories with low-margin electronics.
- Prepare stock and delivery capacity before the October–November peak.
- Prioritise retention of Champions and win-back of At Risk customers.

## Power BI Dashboard

| Page | Contents |
|---|---|
| Executive Overview | KPI cards, monthly revenue trend, category sales, revenue vs profit |
| Sales Performance | City sales, payment methods, top 10 products, monthly trend |
| Customer Analytics | RFM segments, top 10 customers, repeat rate, new vs returning customers |
| Profitability Analysis | Margin, category profit, discount impact, top 10 products by profit |

![Executive Overview](images/dashboard_screenshots/page1.png)
![Sales Performance](images/dashboard_screenshots/page2.png)
![Customer Analytics](images/dashboard_screenshots/page3.png)
![Profitability Analysis](images/dashboard_screenshots/page4.png)

## SQL Scripts

The `sql/` folder contains a MySQL schema with four tables and queries using joins, subqueries, CTEs and window functions.

These scripts have **not yet been run on a MySQL server**. The results above come from the Python pipeline and Power BI.

## How to Run

1. Install Python 3.10 or later.
2. Clone this repository and open the folder in VS Code.
3. Run:

```
python run_all.py
```

This creates the data, cleans it and builds the charts, RFM segments, Excel report and insights.

To open the dashboard, use `powerbi/ecommerce_dashboard.pbix` in Power BI Desktop. To refresh its data, update the file paths under **Data source settings**.

## Project Structure

```
data/        raw and processed CSV files
notebooks/   exploratory analysis notebook
src/         Python scripts
sql/         MySQL schema and queries
powerbi/     dashboard, DAX measures and build notes
reports/     Excel report and insights
images/      charts and dashboard screenshots
run_all.py   runs the full Python pipeline
```
