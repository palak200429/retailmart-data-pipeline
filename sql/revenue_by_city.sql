-- revenue_by_city.sql
-- Total revenue generated per city, sorted highest to lowest.

SELECT
    city,
    SUM(total_revenue) AS city_revenue
FROM retail_sales
GROUP BY city
ORDER BY city_revenue DESC;
