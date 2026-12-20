USE counter;
-- 1 through 5. Catalogue and baskets
SELECT id,name,price,stock FROM products ORDER BY price;
SELECT name,stock FROM products WHERE stock<10;
SELECT c.name,COUNT(*) FROM categories c JOIN products p ON c.id=p.category GROUP BY c.id;
SELECT * FROM basket WHERE user=2;
SELECT user,SUM(subtotal) FROM basket GROUP BY user;
-- 6 through 10. Orders
CALL recent_orders(2);
SELECT o.id,o.placed,p.amount FROM orders o JOIN payments p ON o.id=p.oid ORDER BY o.placed DESC,o.id DESC LIMIT 10;
SELECT oid,product,qty,price,qty*price AS cents FROM order_lines WHERE oid=1;
SELECT user,COUNT(*) AS purchases FROM orders GROUP BY user;
SELECT u.name FROM users u WHERE NOT EXISTS(SELECT 1 FROM orders o WHERE o.user=u.id);
-- 11 through 15. Sales
SELECT SUM(amount) AS revenue_cents FROM payments;
SELECT AVG(amount) AS mean_order_cents FROM payments;
SELECT DATE(placed),SUM(amount) FROM orders JOIN payments ON id=oid GROUP BY DATE(placed);
SELECT p.name,SUM(l.qty*l.price) AS cents FROM order_lines l JOIN products p ON p.id=l.product GROUP BY p.id ORDER BY cents DESC;
SELECT oid,total FROM totals WHERE total>(SELECT AVG(amount) FROM payments);
-- 16 through 19. Audits, expect no rows
SELECT o.id FROM orders o LEFT JOIN payments p ON o.id=p.oid WHERE p.oid IS NULL;
SELECT o.id FROM orders o LEFT JOIN totals t ON o.id=t.oid WHERE t.oid IS NULL;
SELECT * FROM payments JOIN totals USING(oid) WHERE amount<>total;
SELECT p.id,p.stock,COALESCE(SUM(m.delta),0) AS calculated FROM products p LEFT JOIN movements m ON p.id=m.product GROUP BY p.id HAVING p.stock<>calculated;
-- 20 through 22. Inventory and access path
SELECT * FROM movements WHERE product=1 ORDER BY stamp,id;
SELECT SUM(price*stock) AS stock_at_retail FROM products;
EXPLAIN ANALYZE SELECT id,placed FROM orders WHERE user=2 ORDER BY placed DESC,id DESC LIMIT 10;
