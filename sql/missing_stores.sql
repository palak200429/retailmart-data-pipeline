-- missing_stores.sql
-- Identifies stores that exist in the store master data but have no
-- recorded sales activity in retail_sales. Useful for spotting stores
-- with reporting gaps or genuinely zero sales for the period.

SELECT
    store_id,
    store_name,
    city,
    region
FROM stores
WHERE store_id NOT IN (SELECT DISTINCT store_id FROM retail_sales);
