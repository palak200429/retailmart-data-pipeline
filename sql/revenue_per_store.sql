-- revenue_per_store.sql
-- Task 5 / 11: Find total revenue per store per day.

SELECT
    store_name,
    sale_date,
    SUM(total_revenue) AS daily_revenue
FROM retail_sales
GROUP BY store_name, sale_date
ORDER BY sale_date ASC, daily_revenue DESC;
