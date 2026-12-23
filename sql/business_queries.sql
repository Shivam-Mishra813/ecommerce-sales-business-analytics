USE ecommerce_analytics;

-- Q1. Total revenue aur profit (business ka size aur kamaai)
-- JOIN se status milta hai, sirf Delivered ginte hain
SELECT ROUND(SUM(d.revenue),2) AS total_revenue, ROUND(SUM(d.profit),2) AS total_profit,
       ROUND(100.0*SUM(d.profit)/SUM(d.revenue),2) AS margin_pct
FROM order_details d INNER JOIN orders o ON o.order_id = d.order_id
WHERE o.order_status = 'Delivered';

-- Q2. Sabse zyada revenue wale products (stock aur marketing priority)
SELECT p.product_name, ROUND(SUM(d.revenue),2) AS revenue,
       RANK() OVER (ORDER BY SUM(d.revenue) DESC) AS revenue_rank
FROM order_details d
JOIN orders o ON o.order_id = d.order_id
JOIN products p ON p.product_id = d.product_id
WHERE o.order_status = 'Delivered'
GROUP BY p.product_id, p.product_name
ORDER BY revenue DESC LIMIT 10;

-- Q3. Category profit (kahan invest karein). DENSE_RANK mein rank number skip nahi hote
SELECT p.category, ROUND(SUM(d.profit),2) AS profit,
       DENSE_RANK() OVER (ORDER BY SUM(d.profit) DESC) AS profit_rank
FROM order_details d
JOIN orders o ON o.order_id = d.order_id
JOIN products p ON p.product_id = d.product_id
WHERE o.order_status = 'Delivered'
GROUP BY p.category
ORDER BY profit DESC;

-- Q4. Top 10 customers (VIP retention)
SELECT o.customer_id, COUNT(DISTINCT o.order_id) AS orders_count, ROUND(SUM(d.revenue),2) AS spend
FROM orders o JOIN order_details d ON d.order_id = o.order_id
WHERE o.order_status = 'Delivered'
GROUP BY o.customer_id
ORDER BY spend DESC LIMIT 10;

-- Q5. Monthly trend: LAG pichhla mahina deta hai, LEAD agla
WITH monthly AS (
  SELECT DATE_FORMAT(o.order_date,'%Y-%m') AS ym, SUM(d.revenue) AS revenue
  FROM orders o JOIN order_details d ON d.order_id = o.order_id
  WHERE o.order_status = 'Delivered'
  GROUP BY DATE_FORMAT(o.order_date,'%Y-%m')
)
SELECT ym, ROUND(revenue,2) AS revenue,
       ROUND(100.0*(revenue - LAG(revenue) OVER (ORDER BY ym)) / LAG(revenue) OVER (ORDER BY ym),2) AS mom_growth_pct,
       ROUND(LEAD(revenue) OVER (ORDER BY ym),2) AS next_month_revenue
FROM monthly ORDER BY ym;

-- Q6. City wise revenue (regional marketing)
SELECT c.city, ROUND(SUM(d.revenue),2) AS revenue
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
JOIN order_details d ON d.order_id = o.order_id
WHERE o.order_status = 'Delivered'
GROUP BY c.city ORDER BY revenue DESC;

-- Q7. Payment method usage (checkout aur COD policy)
SELECT payment_method, COUNT(*) AS orders_count,
       ROUND(100.0*COUNT(*)/SUM(COUNT(*)) OVER (),2) AS share_pct
FROM orders WHERE order_status = 'Delivered'
GROUP BY payment_method ORDER BY orders_count DESC;

-- Q8. Average Order Value: pehle har order ka total (subquery), phir average
SELECT ROUND(AVG(order_total),2) AS aov
FROM (SELECT o.order_id, SUM(d.revenue) AS order_total
      FROM orders o JOIN order_details d ON d.order_id = o.order_id
      WHERE o.order_status = 'Delivered'
      GROUP BY o.order_id) t;

-- Q9. Repeat customers: HAVING groups ko filter karta hai (WHERE rows ko)
WITH c AS (
  SELECT customer_id, COUNT(*) AS orders_count
  FROM orders WHERE order_status = 'Delivered'
  GROUP BY customer_id
)
SELECT COUNT(*) AS customers,
       SUM(CASE WHEN orders_count > 1 THEN 1 ELSE 0 END) AS repeat_customers,
       ROUND(100.0*SUM(CASE WHEN orders_count > 1 THEN 1 ELSE 0 END)/COUNT(*),2) AS repeat_rate_pct
FROM c;

SELECT customer_id, COUNT(*) AS orders_count FROM orders
WHERE order_status = 'Delivered'
GROUP BY customer_id HAVING COUNT(*) > 1
ORDER BY orders_count DESC, customer_id LIMIT 20;

-- Q10. Low performing products. LEFT JOIN se bina sale wala product bhi dikhega
WITH sales AS (
  SELECT d.product_id, SUM(d.quantity) AS units, SUM(d.revenue) AS revenue
  FROM order_details d JOIN orders o ON o.order_id = d.order_id
  WHERE o.order_status = 'Delivered'
  GROUP BY d.product_id
)
SELECT p.product_name, COALESCE(s.units,0) AS units, ROUND(COALESCE(s.revenue,0),2) AS revenue
FROM products p LEFT JOIN sales s ON s.product_id = p.product_id
ORDER BY revenue, p.product_name LIMIT 10;
