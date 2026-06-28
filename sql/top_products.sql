-- top_products.sql
-- Task 4 / 10: Find the Top 3 best-selling products by total quantity sold.

SELECT
    product_name,
    SUM(quantity) AS total_quantity_sold
FROM retail_sales
GROUP BY product_name
ORDER BY total_quantity_sold DESC
LIMIT 3;
