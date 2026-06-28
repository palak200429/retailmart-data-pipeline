-- daily_revenue.sql
-- Total revenue generated across all stores per calendar day,
-- ordered chronologically.

SELECT
    sale_date,
    SUM(total_revenue) AS daily_revenue
FROM retail_sales
GROUP BY sale_date
ORDER BY sale_date ASC;
