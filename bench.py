import sqlite3 as sql,statistics as st,time,csv,os,platform
from pathlib import Path
def run():
    query='SELECT id,placed FROM orders WHERE user=42 ORDER BY placed DESC,id DESC LIMIT 10'
    with open('timings.csv','w',newline='') as f,open('plans.txt','w') as log:
        print(platform.platform(),platform.python_version(),sql.sqlite_version,query,file=log)
        out=csv.writer(f)
        out.writerow(['Rows','Index','Median us','Added bytes','Build ms']+[f'Run {i+1}' for i in range(31)])
        for size in (1000,10000,100000,1000000):
            import tempfile
            with tempfile.TemporaryDirectory() as tmp:
                path=Path(tmp)/'test.db'
                c=sql.connect(path)
                c.execute(next(x for x in Path('schema.sql').read_text().splitlines() if x.startswith('CREATE TABLE orders')))
                # Standalone table, synthetic user identifiers
                c.execute("WITH RECURSIVE n(x) AS (VALUES(1) UNION ALL SELECT x+1 FROM n WHERE x<?) INSERT INTO orders SELECT x,1+(x-1)%100,datetime('2023-01-01','+'||x||' minutes') FROM n",(size,))
                c.commit()
                expected=c.execute(query).fetchall()
                for name,cols in [('None',''),('User','user'),('History','user,placed DESC,id DESC')]:
                    c.execute('VACUUM')
                    base=path.stat().st_size
                    t=time.perf_counter()
                    if cols:c.execute(f'CREATE INDEX ix ON orders({cols})')
                    build=round(1000*(time.perf_counter()-t),3) if cols else 0
                    print(size,name,c.execute('EXPLAIN QUERY PLAN '+query+' -- '+name).fetchall(),file=log)
                    sample=[]
                    for i in range(36):
                        start=time.perf_counter_ns()
                        result=c.execute(query).fetchall()
                        elapsed=(time.perf_counter_ns()-start)/1000
                        assert result==expected
                        if i>=5:sample.append(elapsed)
                    row=[size,name,st.median(sample),path.stat().st_size-base,build]
                    print(row)
                    out.writerow(row+sample)
                    c.execute('DROP INDEX IF EXISTS ix')
                c.close()
if __name__=='__main__':run()
