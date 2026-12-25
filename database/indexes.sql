-- Index complémentaires pour les lectures métier.
-- Ajoute un index utile aux recherches ou à l'unicité.
CREATE INDEX IF NOT EXISTS idx_orders_user_created ON orders(user_id, created_at DESC);
-- Ajoute un index utile aux recherches ou à l'unicité.
CREATE INDEX IF NOT EXISTS idx_orders_status_created ON orders(status, created_at DESC);
-- Ajoute un index utile aux recherches ou à l'unicité.
CREATE INDEX IF NOT EXISTS idx_products_category ON products(category_id);
-- Ajoute un index utile aux recherches ou à l'unicité.
CREATE INDEX IF NOT EXISTS idx_order_items_order ON order_items(order_id);
-- Ajoute un index utile aux recherches ou à l'unicité.
CREATE INDEX IF NOT EXISTS idx_transactions_user_created ON transactions(user_id, created_at DESC);
-- Ajoute un index utile aux recherches ou à l'unicité.
CREATE INDEX IF NOT EXISTS idx_transactions_order ON transactions(order_id);

