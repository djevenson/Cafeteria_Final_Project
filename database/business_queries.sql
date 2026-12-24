-- Q1. Quels produits disponibles sont proposés par catégorie ?
SELECT c.category_name,p.product_name,p.price,p.quantity
FROM products p JOIN categories c USING(category_id)
WHERE p.is_available AND p.quantity>0 ORDER BY c.category_name,p.product_name;

-- Q2. Quelles commandes sont en attente ou en préparation ?
SELECT order_id,user_id,status,total,created_at FROM orders
WHERE status IN ('PENDING','CONFIRMED','PREPARING') ORDER BY created_at;

-- Q3. Quel montant des commandes terminées par jour ?
SELECT created_at::date AS jour,count(*) AS commandes,sum(total) AS montant
FROM orders WHERE status='COMPLETED' GROUP BY 1 ORDER BY 1 DESC;

-- Q4. Quels articles sont les plus vendus parmi les commandes non annulées ?
SELECT i.product_name,sum(i.quantity) AS quantite
FROM order_items i JOIN orders o USING(order_id)
WHERE o.status<>'CANCELLED' GROUP BY i.product_name ORDER BY quantite DESC;

-- Q5. Quel est le solde et le total des débits réussis par utilisateur ?
SELECT u.user_id,u.username,u.balance,coalesce(sum(t.amount),0) AS debits
FROM users u LEFT JOIN transactions t ON t.user_id=u.user_id
  AND t.transaction_type='DEBIT' AND t.status='SUCCESS'
GROUP BY u.user_id,u.username,u.balance ORDER BY debits DESC;

-- Q6. Quels produits ont un stock faible ?
SELECT product_id,product_name,quantity FROM products
WHERE is_available AND quantity<=5 ORDER BY quantity,product_name;

