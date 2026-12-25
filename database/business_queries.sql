-- Q1. Quels produits disponibles sont proposés par catégorie ?
-- Joint les catégories et les produits disponibles.
SELECT c.category_name,p.product_name,p.price,p.quantity
FROM products p JOIN categories c USING(category_id)
WHERE p.is_available AND p.quantity>0 ORDER BY c.category_name,p.product_name;

-- Q2. Quelles commandes sont en attente ou en préparation ?
-- Liste les commandes encore à préparer.
SELECT order_id,user_id,status,total,created_at FROM orders
WHERE status IN ('PENDING','CONFIRMED','PREPARING') ORDER BY created_at;

-- Q3. Quel montant des commandes terminées par jour ?
-- Additionne les commandes terminées par jour.
SELECT created_at::date AS jour,count(*) AS commandes,sum(total) AS montant
FROM orders WHERE status='COMPLETED' GROUP BY 1 ORDER BY 1 DESC;

-- Q4. Quels articles sont les plus vendus parmi les commandes non annulées ?
-- Additionne les quantités des articles commandés.
SELECT i.product_name,sum(i.quantity) AS quantite
FROM order_items i JOIN orders o USING(order_id)
WHERE o.status<>'CANCELLED' GROUP BY i.product_name ORDER BY quantite DESC;

-- Q5. Quel est le solde et le total des débits réussis par utilisateur ?
-- Associe chaque compte à ses débits réussis.
SELECT u.user_id,u.username,u.balance,coalesce(sum(t.amount),0) AS debits
FROM users u LEFT JOIN transactions t ON t.user_id=u.user_id
  AND t.transaction_type='DEBIT' AND t.status='SUCCESS'
GROUP BY u.user_id,u.username,u.balance ORDER BY debits DESC;

-- Q6. Quels produits ont un stock faible ?
-- Repère les produits dont le stock est faible.
SELECT product_id,product_name,quantity FROM products
WHERE is_available AND quantity<=5 ORDER BY quantity,product_name;

