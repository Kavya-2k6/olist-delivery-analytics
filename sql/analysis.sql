-- Q1: Overall late delivery rate for delivered orders
-- Business question: How often do we miss the promised delivery date?

SELECT
    COUNT(*) AS delivered_orders,
    SUM(CASE WHEN order_delivered_customer_date > order_estimated_delivery_date
             THEN 1 ELSE 0 END) AS late_orders,
    ROUND(
        100.0 * SUM(CASE WHEN order_delivered_customer_date > order_estimated_delivery_date
                         THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS late_rate_pct
FROM orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NOT NULL;

-- Q2: Late delivery rate by seller state (states with at least 100 orders)
-- Business question: Which seller regions cause the most late deliveries?

WITH order_sellers AS (
    SELECT DISTINCT
        o.order_id,
        s.seller_state,
        CASE WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date
             THEN 1 ELSE 0 END AS is_late
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    JOIN sellers s ON s.seller_id = oi.seller_id
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
)
SELECT
    seller_state,
    COUNT(*) AS delivered_orders,
    SUM(is_late) AS late_orders,
    ROUND(100.0 * SUM(is_late) / COUNT(*), 2) AS late_rate_pct
FROM order_sellers
GROUP BY seller_state
HAVING COUNT(*) >= 100
ORDER BY late_rate_pct DESC;

-- Q3: Late delivery rate by month of purchase
-- Business question: Is lateness getting better or worse over time?

SELECT
    substr(order_purchase_timestamp, 1, 7) AS purchase_month,
    COUNT(*) AS delivered_orders,
    SUM(CASE WHEN order_delivered_customer_date > order_estimated_delivery_date
             THEN 1 ELSE 0 END) AS late_orders,
    ROUND(
        100.0 * SUM(CASE WHEN order_delivered_customer_date > order_estimated_delivery_date
                         THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS late_rate_pct
FROM orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NOT NULL
GROUP BY purchase_month
HAVING COUNT(*) >= 100
ORDER BY purchase_month;

-- Q4: Late delivery rate by product category (English names, at least 100 orders)
-- Business question: Do some product types arrive late more often?

WITH order_categories AS (
    SELECT DISTINCT
        o.order_id,
        COALESCE(t.product_category_name_english, 'unknown') AS category,
        CASE WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date
             THEN 1 ELSE 0 END AS is_late
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    JOIN products p ON p.product_id = oi.product_id
    LEFT JOIN category_translation t
        ON t.product_category_name = p.product_category_name
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
)
SELECT
    category,
    COUNT(*) AS delivered_orders,
    SUM(is_late) AS late_orders,
    ROUND(100.0 * SUM(is_late) / COUNT(*), 2) AS late_rate_pct
FROM order_categories
GROUP BY category
HAVING COUNT(*) >= 100
ORDER BY late_rate_pct DESC;

-- Q5: Average days early or late by seller state (at least 100 orders)
-- Business question: By how much do late orders miss the promise, on average?

SELECT
    ROUND(AVG(julianday(order_delivered_customer_date) - julianday(order_estimated_delivery_date)), 2) AS avg_days_vs_promise,
    ROUND(AVG(CASE WHEN order_delivered_customer_date > order_estimated_delivery_date
                   THEN julianday(order_delivered_customer_date) - julianday(order_estimated_delivery_date)
              END), 2) AS avg_days_late_when_late,
    COUNT(*) AS delivered_orders
FROM orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NOT NULL;

  -- Q6: Late delivery rate by seller (sellers with at least 50 delivered orders)
-- Business question: Do a few sellers cause most of the late deliveries?

WITH seller_orders AS (
    SELECT DISTINCT
        oi.seller_id,
        o.order_id,
        CASE WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date
             THEN 1 ELSE 0 END AS is_late
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
)
SELECT
    seller_id,
    COUNT(*) AS delivered_orders,
    SUM(is_late) AS late_orders,
    ROUND(100.0 * SUM(is_late) / COUNT(*), 2) AS late_rate_pct
FROM seller_orders
GROUP BY seller_id
HAVING COUNT(*) >= 50
ORDER BY late_orders DESC
LIMIT 20;

-- Q7: Sellers with the highest late rate (at least 50 delivered orders)
-- Business question: Which sellers are late most often, regardless of volume?

WITH seller_orders AS (
    SELECT DISTINCT
        oi.seller_id,
        o.order_id,
        CASE WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date
             THEN 1 ELSE 0 END AS is_late
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
)
SELECT
    seller_id,
    COUNT(*) AS delivered_orders,
    SUM(is_late) AS late_orders,
    ROUND(100.0 * SUM(is_late) / COUNT(*), 2) AS late_rate_pct
FROM seller_orders
GROUP BY seller_id
HAVING COUNT(*) >= 50
ORDER BY late_rate_pct DESC
LIMIT 20;

-- Q8: Concentration of late orders across sellers
-- Business question: What share of late orders comes from the top 10% of sellers?

WITH seller_orders AS (
    SELECT DISTINCT oi.seller_id, o.order_id,
           CASE WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date
                THEN 1 ELSE 0 END AS is_late
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
),
seller_totals AS (
    SELECT seller_id, SUM(is_late) AS late_orders
    FROM seller_orders
    GROUP BY seller_id
),
ranked AS (
    SELECT seller_id, late_orders,
           ROW_NUMBER() OVER (ORDER BY late_orders DESC) AS rnk,
           COUNT(*) OVER () AS n_sellers
    FROM seller_totals
)
SELECT
    n_sellers,
    SUM(CASE WHEN rnk <= 0.10 * n_sellers THEN late_orders ELSE 0 END) AS late_from_top10pct,
    SUM(late_orders) AS total_late,
    ROUND(100.0 * SUM(CASE WHEN rnk <= 0.10 * n_sellers THEN late_orders ELSE 0 END)
          / SUM(late_orders), 2) AS share_from_top10pct
FROM ranked;