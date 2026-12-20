"""Read-only checks for the running course database."""
import os
from contextlib import closing
from mysql_db import MySQL
assert os.getenv('COUNTER_USER'), 'Set COUNTER_USER and COUNTER_PASSWORD first'
with closing(MySQL()) as db:
    for q in ['SELECT COUNT(*) AS products FROM products','SELECT COUNT(*) AS orders FROM orders','SELECT * FROM basket WHERE user=?','SELECT user FROM users AS u JOIN orders AS o ON u.id=o.user LIMIT 1']:
        print(db.execute(q,(2,) if '?' in q else ()).fetchall())
    for q in ['SELECT o.id FROM orders o LEFT JOIN payments p ON o.id=p.oid LEFT JOIN totals t ON o.id=t.oid WHERE p.oid IS NULL OR t.oid IS NULL OR t.total<>p.amount',
              'SELECT p.id,p.stock,COALESCE(SUM(m.delta),0) AS calculated FROM products p LEFT JOIN movements m ON p.id=m.product GROUP BY p.id HAVING p.stock<>calculated']:
        assert not db.execute(q).fetchall()
    print('MySQL reconciliation passed')
