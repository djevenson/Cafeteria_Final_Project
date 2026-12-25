-- Prix en gourdes (Gdes), conversion fixe de démonstration : 1 USD = 130,8138 Gdes (BRH, 24/12/2026).
-- Données fictives pour une base de démonstration déjà initialisée.
BEGIN;
-- Ajoute les catégories fictives si elles n'existent pas encore.
INSERT INTO categories(category_name, description)
VALUES ('Repas', 'Plats préparés'), ('Boissons', 'Boissons du menu'), ('Collations', 'Petites collations')
ON CONFLICT (category_name) DO NOTHING;

-- Ajoute les produits de démonstration dans leur catégorie.
INSERT INTO products(category_id, product_name, description, price, quantity)
SELECT c.category_id, p.name, p.description, p.price, p.quantity
FROM (VALUES
  ('Repas', 'Sandwich', 'Sandwich du jour', 589, 20),
  ('Repas', 'Salade', 'Salade fraîche', 654, 15),
  ('Boissons', 'Eau', 'Bouteille', 131, 40),
  ('Collations', 'Fruit', 'Fruit de saison', 164, 30),
  ('Repas', 'Gratiné', 'Gratiné du jour', 250, 20),
  ('Repas', 'Pizza', 'Pizza du jour', 250, 20)
) AS p(category_name, name, description, price, quantity)
JOIN categories c ON c.category_name = p.category_name
WHERE NOT EXISTS (
  SELECT 1 FROM products existing
  WHERE existing.category_id = c.category_id AND existing.product_name = p.name
);
COMMIT;

