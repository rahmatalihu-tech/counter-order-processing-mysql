"""Exercise a disposable copy of the local shop."""
import os,tempfile
from pathlib import Path
os.environ.pop('COUNTER_USER',None)
import app
with tempfile.TemporaryDirectory() as tmp:
    app.app.config['DB']=Path(tmp)/'test.db'
    app.seed()
    c=app.app.test_client()
    def post(action,**args):
        with c.session_transaction() as s:token=s['token']
        response=c.post('/',data=dict(action=action,token=token,**args),follow_redirects=True)
        assert response.status_code==200
        return response.text
    c.get('/')
    assert 'Sales by product' in post('login',name='manager',pw='Desk-demo-1')
    assert 'Test pen' in post('save',title='Test pen',price=120,extra=10,id='',category=2)
    post('exit')
    assert 'Shop the collection' in post('join',name='testuser',pw='example123')
    assert 'Grid notebook' not in c.get('/?cat=Writing').text
    post('add',id=1)
    assert 'Cart saved' in post('fail')
    assert 'Order #73' in post('pay')
    print('Local web tests passed')
