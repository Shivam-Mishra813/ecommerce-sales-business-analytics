USE ecommerce_analytics;

-- A. Order status split (cancel aur return se kitna nuksaan)
SELECT o.order_status, COUNT(DISTINCT o.order_id) AS orders_count, ROUND(SUM(d.revenue),2) AS value
FROM orders o JOIN order_details d ON d.order_id = o.order_id
GROUP BY o.order_status ORDER BY orders_count DESC;

-- B. CASE: discount band ka profit par asar
SELECT CASE WHEN d.discount = 0 THEN '1. No discount'
            WHEN d.discount <= 0.10 THEN '2. 5-10%'
            WHEN d.discount <= 0.20 THEN '3. 15-20%'
            ELSE '4. Above 20%' END AS discount_band,
       ROUND(SUM(d.revenue),2) AS revenue,
       ROUND(100.0*SUM(d.profit)/SUM(d.revenue),2) AS margin_pct
FROM order_details d JOIN orders o ON o.order_id = d.order_id
WHERE o.order_status = 'Delivered'
GROUP BY 1 ORDER BY 1;

-- C. Subquery: average se zyada price wale products
SELECT product_name, unit_price FROM products
WHERE unit_price > (SELECT AVG(unit_price) FROM products)
ORDER BY unit_price DESC;

-- D. Monthly customer retention: pichhle mahine ke kitne customers wapas aaye
WITH active AS (
  SELECT DISTINCT customer_id, DATE_FORMAT(order_date,'%Y-%m') AS ym
  FROM orders WHERE order_status = 'Delivered'
),
months AS (
  SELECT ym, LEAD(ym) OVER (ORDER BY ym) AS next_ym
  FROM (SELECT DISTINCT ym FROM active) x
)
SELECT m.next_ym AS month_name, COUNT(a.customer_id) AS previous_month_customers,
       COUNT(b.customer_id) AS retained,
       ROUND(100.0*COUNT(b.customer_id)/COUNT(a.customer_id),2) AS retention_pct
FROM months m
JOIN active a ON a.ym = m.ym
LEFT JOIN active b ON b.customer_id = a.customer_id AND b.ym = m.next_ym
WHERE m.next_ym IS NOT NULL
GROUP BY m.next_ym ORDER BY m.next_ym;

-- E. RFM segmentation SQL mein (same logic src/rfm.py mein bhi hai)
WITH base AS (
  SELECT o.customer_id,
         DATEDIFF('2026-12-01', MAX(o.order_date)) AS recency,
         COUNT(DISTINCT o.order_id) AS frequency,
         SUM(d.revenue) AS monetary
  FROM orders o JOIN order_details d ON d.order_id = o.order_id
  WHERE o.order_status = 'Delivered'
  GROUP BY o.customer_id
),
pr AS (
  SELECT customer_id,
         PERCENT_RANK() OVER (ORDER BY recency DESC) AS rp,
         PERCENT_RANK() OVER (ORDER BY frequency) AS fp,
         PERCENT_RANK() OVER (ORDER BY monetary) AS mp
  FROM base
),
s AS (
  SELECT customer_id, LEAST(5, 1+FLOOR(rp*5)) AS r, LEAST(5, 1+FLOOR(fp*5)) AS f,
         LEAST(5, 1+FLOOR(mp*5)) AS m
  FROM pr
)
SELECT CASE WHEN r>=4 AND f>=4 AND m>=4 THEN 'Champions'
            WHEN r>=3 AND f>=4 THEN 'Loyal Customers'
            WHEN r>=3 AND f>=2 THEN 'Potential Loyalists'
            WHEN r>=3 THEN 'New or Occasional'
            WHEN f>=3 OR m>=3 THEN 'At Risk'
            ELSE 'Lost' END AS segment,
       COUNT(*) AS customers
FROM s GROUP BY 1 ORDER BY customers DESC;
