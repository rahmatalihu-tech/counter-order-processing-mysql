import os
os.environ.pop("COUNTER_USER",None)
import app as a,tempfile,sqlite3,threading
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
def run():
    with tempfile.TemporaryDirectory() as tmp:
        a.app.config['DB']=Path(tmp)/'test.db'
        a.seed()
        with closing(a.connect()) as db:
            q=db.execute
            def state():
                return [list(map(tuple,q('SELECT * FROM '+t))) for t in ('cart','products','orders','lines','movements','payments')]
            q('INSERT INTO cart VALUES(2,1,1)')
            db.commit()
            before=state()
            try:
                with db:a.checkout(db,2,True)
            except ValueError:pass
            assert before==state()
            print('Decline restored all six tables')
            q('INSERT INTO cart VALUES(2,2,999)')
            db.commit()
            before=state()
            try:
                with db:a.checkout(db,2)
            except sqlite3.IntegrityError:pass
            assert state()==before
            print('Oversized basket rolled back')
            q('DELETE FROM cart')
            q('INSERT INTO movements(product,delta) SELECT id,1-stock FROM products WHERE id=1')
            q('INSERT INTO cart VALUES(1,1,1),(2,1,1)')
            db.commit()
            barrier=threading.Barrier(2)
            def buy(u):
                with closing(a.connect()) as con:
                    barrier.wait()
                    try:
                        with con:a.checkout(con,u)
                        return 1
                    except sqlite3.IntegrityError:return 0
            with ThreadPoolExecutor(2) as pool:assert sum(pool.map(buy,[1,2]))==1
            assert q('SELECT stock FROM products WHERE id=1').fetchone()[0]==0
            assert q('SELECT count(*) FROM cart').fetchone()[0]==1
            assert q('SELECT count(*) FROM payments').fetchone()[0]==73
            assert not q('PRAGMA foreign_key_check').fetchall()
            assert not q('SELECT * FROM totals JOIN payments USING(oid) WHERE total<>amount').fetchall()
            assert not q('SELECT product FROM movements JOIN products ON product=products.id GROUP BY product HAVING sum(delta)<>stock').fetchall()
            print('Last unit sold once. Payments, stock and references reconcile.')
if __name__=='__main__':run()
