-- missing_products.sql
-- Identifies products that exist in the product master data but have
-- never appeared in a single valid sale recorded in retail_sales.
-- Useful for spotting slow-moving or completely inactive stock.

SELECT
    product_id,
    product_name,
    category,
    price
FROM products
WHERE product_id NOT IN (SELECT DISTINCT product_id FROM retail_sales);
