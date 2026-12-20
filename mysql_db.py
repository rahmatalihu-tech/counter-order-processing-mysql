"""Small bridge for the queries used by Counter."""
import os,pymysql,sqlite3
class MySQL:
    def __init__(self):
        self.conn=pymysql.connect(host='127.0.0.1',port=int(os.getenv('COUNTER_PORT','3306')),
            user=os.environ['COUNTER_USER'],password=os.environ['COUNTER_PASSWORD'],
            database='counter',cursorclass=pymysql.cursors.DictCursor,autocommit=True)
        self.execute("SET time_zone='+00:00'")
    def __enter__(self):
        self.conn.begin()
        return self
    def __exit__(self,kind,*args):
        if kind:self.conn.rollback()
        else:self.conn.commit()
    def close(self):self.conn.close()
    def execute(self,sql,params=()):
        if sql=='BEGIN IMMEDIATE':return
        sql=sql.replace('lines','order_lines').replace('?','%s').replace('ON CONFLICT(user,product) DO UPDATE SET','ON DUPLICATE KEY UPDATE')
        if sql=='SELECT * FROM basket WHERE user=%s':
            sql='SELECT c.product,c.qty,p.price FROM cart c JOIN products p ON p.id=c.product WHERE c.user=%s ORDER BY c.product FOR UPDATE'
        cursor=self.conn.cursor()
        try:cursor.execute(sql,params)
        except pymysql.MySQLError as exc:
            if exc.args[0] in (3819,1062,1452):raise sqlite3.IntegrityError() from exc
            raise
        return cursor
