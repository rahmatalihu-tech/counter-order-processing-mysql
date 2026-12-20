from flask import Flask,request,session,redirect,flash,render_template,abort
from werkzeug.security import generate_password_hash,check_password_hash
import secrets,sqlite3,os
from pathlib import Path
from contextlib import closing
root=Path(__file__).resolve().parent
app=Flask(__name__)
app.secret_key=secrets.token_bytes(32)
app.config['DB']=root/'counter.db'
def connect():
    if os.getenv("COUNTER_USER"):
        from mysql_db import MySQL
        return MySQL()
    db=sqlite3.connect(app.config['DB'],timeout=10)
    db.row_factory=sqlite3.Row
    db.execute('PRAGMA foreign_keys=ON')
    return db
def seed():
    if os.getenv("COUNTER_USER"):return
    if Path(app.config['DB']).exists():return
    with closing(connect()) as db,db:
        db.executescript((root/'schema.sql').read_text())
        db.executemany('INSERT INTO users VALUES(?,?,?,?)',[(1,'manager',generate_password_hash('Desk-demo-1'),1),(2,'shopper',generate_password_hash('Desk-demo-2'),0)])
        db.executemany('INSERT INTO categories(name) VALUES(?)',[(i,) for i in ['Paper','Writing','Accessories']])
        for i,(name,k,price,stock) in enumerate([('Grid notebook',1,1450,82),('Ink roller',2,600,61),('Walnut tray',3,3400,29),('Weekly planner',1,1850,68),('Graphite set',2,950,31),('Brass clips',3,800,48)],1):
            db.execute('INSERT INTO products VALUES(?,?,?,?,0)',(i,k,name,price))
            db.execute('INSERT INTO movements(product,delta) VALUES(?,?)',(i,stock))
        for i in range(1,73):
            db.execute("INSERT INTO orders VALUES(?,2,datetime('2026-11-01','+'||?||' hours'))",(i,5*i))
            db.execute('INSERT INTO lines SELECT ?,id,?,price FROM products WHERE id=?',(i,1+i%2,1+i%6))
            db.execute('INSERT INTO payments(oid,amount) SELECT oid,total FROM totals WHERE oid=?',(i,))
        db.execute('UPDATE movements SET stamp=COALESCE((SELECT placed FROM orders WHERE id=oid),"2026-10-31 00:00:00")'.replace('"2026-10-31 00:00:00"',"'2026-10-31 00:00:00'"))
def checkout(db,u,fail=False):
    db.execute('BEGIN IMMEDIATE')
    rows=db.execute('SELECT * FROM basket WHERE user=?',(u,)).fetchall()
    if not rows:raise ValueError('Your cart is empty.')
    oid=db.execute('INSERT INTO orders(user) VALUES(?)',(u,)).lastrowid
    for r in rows:
        db.execute('INSERT INTO lines VALUES(?,?,?,?)',(oid,r['product'],r['qty'],r['price']))
    if fail:raise ValueError('Simulated payment declined. Cart saved.')
    db.execute('INSERT INTO payments(oid,amount) SELECT oid,total FROM totals WHERE oid=?',(oid,))
    db.execute('DELETE FROM cart WHERE user=?',(u,))
    return oid
@app.route('/',methods=['GET','POST'])
def home():
    session.setdefault('token',secrets.token_hex(20))
    with closing(connect()) as db:
        q=db.execute
        u=session.get('user')
        me=q('SELECT * FROM users WHERE id=?',(u,)).fetchone()
        if request.method=='POST':
            f=request.form
            if f.get('token')!=session['token']:abort(400)
            a=f['action']
            try:
                with db:
                    if a=='exit':session.clear()
                    elif a in ('join','login'):
                        name=f['name'].strip()
                        if not name or len(f['pw'])<8:raise ValueError('Enter a name and at least eight password characters.')
                        if a=='join':q('INSERT INTO users(name,pw) VALUES(?,?)',(name,generate_password_hash(f['pw'])))
                        row=q('SELECT * FROM users WHERE name=?',(name,)).fetchone()
                        if not row or not check_password_hash(row['pw'],f['pw']):raise ValueError('Check your login details.')
                        session['user']=row['id']
                    elif not me:abort(403)
                    elif a in ('pay','fail'):flash(f'Order #{checkout(db,u,a=="fail")} paid in simulation.')
                    elif a=='add':q('INSERT INTO cart VALUES(?,?,1) ON CONFLICT(user,product) DO UPDATE SET qty=qty+1',(u,f['id']))
                    elif a=='remove':q('DELETE FROM cart WHERE user=? AND product=?',(u,f['id']))
                    elif me['admin'] and a=='save':
                        price,extra=int(f['price']),int(f['extra'])
                        if min(price,extra)<0 or not price or not f['title'].strip():raise ValueError('Check name, price and stock.')
                        if f['id']:
                            pid=f['id']
                            q('UPDATE products SET name=?,price=? WHERE id=?',(f['title'],price,pid))
                        else:pid=q('INSERT INTO products(category,name,price,stock) VALUES(?,?,?,0)',(f['category'],f['title'],price)).lastrowid
                        if extra:q('INSERT INTO movements(product,delta) VALUES(?,?)',(pid,extra))
                    else:abort(403)
            except sqlite3.IntegrityError:flash('Insufficient stock or duplicate entry. Changes rolled back.')
            except ValueError as e:flash(str(e))
            return redirect('/')
        if not me:return render_template('home.html')
        products=q("SELECT p.*,c.name AS kind FROM products p JOIN categories c ON p.category=c.id WHERE p.name LIKE ? AND (?='' OR c.name=?) ORDER BY p.id",('%'+request.args.get('q','')+'%',request.args.get('cat',''),request.args.get('cat',''))).fetchall()
        cart=q('SELECT * FROM basket WHERE user=?',(u,)).fetchall()
        history=q('SELECT o.*,amount,name FROM orders o JOIN payments p ON o.id=p.oid JOIN users u ON o.user=u.id '+('' if me['admin'] else 'WHERE o.user=? ')+'ORDER BY placed DESC,o.id DESC LIMIT 10',() if me['admin'] else (u,)).fetchall()
        sales=q('SELECT p.name,sum(l.qty*l.price) AS value FROM lines l JOIN products p ON l.product=p.id GROUP BY p.id ORDER BY value DESC').fetchall() if me['admin'] else []
        return render_template('home.html',me=me,products=products,cart=cart,history=history,sales=sales)
if __name__=='__main__':
    seed()
    app.run(host='127.0.0.1',port=5050)
