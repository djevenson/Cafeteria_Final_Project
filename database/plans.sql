-- À exécuter sur une base de démonstration après chargement des données.
-- EXPLAIN ANALYZE exécute la requête de lecture et affiche les observations réelles.
EXPLAIN (ANALYZE, BUFFERS)
SELECT order_id,status,total,created_at FROM orders
WHERE user_id=1 ORDER BY created_at DESC;

EXPLAIN (ANALYZE, BUFFERS)
SELECT product_id,product_name,price FROM products
WHERE category_id=1 AND is_available;

