-- ============================================================
--  Sales Analytics Queries
--  Run these against data/sales_warehouse.db
-- ============================================================


-- 1. Total Revenue by Region
SELECT
    r.region_name                    AS Region,
    COUNT(f.sale_id)                 AS Total_Orders,
    SUM(f.quantity)                  AS Units_Sold,
    ROUND(SUM(f.revenue), 2)         AS Total_Revenue
FROM fact_sales f
JOIN dim_region r ON f.region_id = r.region_id
GROUP BY r.region_name
ORDER BY Total_Revenue DESC;


-- 2. Top 5 Best-Selling Products by Revenue
SELECT
    p.product_name                   AS Product,
    p.category                       AS Category,
    SUM(f.quantity)                  AS Units_Sold,
    ROUND(SUM(f.revenue), 2)         AS Total_Revenue
FROM fact_sales f
JOIN dim_product p ON f.product_id = p.product_id
GROUP BY p.product_name
ORDER BY Total_Revenue DESC
LIMIT 5;


-- 3. Monthly Revenue Trend
SELECT
    SUBSTR(f.order_date, 1, 7)       AS Month,
    COUNT(f.sale_id)                 AS Orders,
    ROUND(SUM(f.revenue), 2)         AS Monthly_Revenue,
    ROUND(AVG(f.revenue), 2)         AS Avg_Order_Value
FROM fact_sales f
GROUP BY Month
ORDER BY Month ASC;


-- 4. Revenue by Category
SELECT
    p.category                       AS Category,
    COUNT(DISTINCT p.product_name)   AS Products,
    ROUND(SUM(f.revenue), 2)         AS Revenue,
    ROUND(SUM(f.revenue) * 100.0 / (SELECT SUM(revenue) FROM fact_sales), 2) AS Revenue_Pct
FROM fact_sales f
JOIN dim_product p ON f.product_id = p.product_id
GROUP BY p.category
ORDER BY Revenue DESC;


-- 5. Region x Category Revenue Breakdown
SELECT
    r.region_name                    AS Region,
    p.category                       AS Category,
    ROUND(SUM(f.revenue), 2)         AS Revenue
FROM fact_sales f
JOIN dim_product p ON f.product_id = p.product_id
JOIN dim_region  r ON f.region_id  = r.region_id
GROUP BY r.region_name, p.category
ORDER BY r.region_name, Revenue DESC;
