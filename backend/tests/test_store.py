import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import database
from app.main import app, attempts

@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(database, 'DB_PATH', tmp_path/'test.sqlite3')
    monkeypatch.setenv('ADMIN_EMAIL','admin@vina.cl')
    monkeypatch.setenv('ADMIN_PASSWORD','UnaClaveAdminSegura123')
    attempts.clear()
    with TestClient(app) as client:
        yield client

def order(key='test-pedido-000001', quantity=2):
    return {'name':'Felipe Salas','email':'felipe@correo.cl','phone':'+56912345678','address':'Calle del Vino 123, Santiago','adult':True,'items':[{'product_id':1,'quantity':quantity}],'idempotency_key':key}

def admin_login(client):
    assert client.post('/api/auth/login',json={'email':'admin@vina.cl','password':'UnaClaveAdminSegura123'}).status_code==200

def test_catalog_and_assets(client):
    data=client.get('/api/products').json()
    assert [p['price'] for p in data[:3]]==[10990,8990,9490]
    assert len(data)==38
    assert {p['type'] for p in data}=={'Tinto','Blanco','Rosado','Espumante'}
    for p in data:
        assert p['description'] and p['pairing'] and p['stock']>=0
        assert client.get(p['image']).status_code==200
    assert 'https://cdn.jsdelivr.net' in client.get('/docs').headers['content-security-policy']
    for url in ['/','/assets/style.css','/assets/app.js','/assets/switzer-regular.woff2','/assets/img/logo_vinaurbana.png']:
        assert client.get(url).status_code==200

def test_register_auth_session_and_logout(client):
    account={'name':'Felipe','email':' FELIPE@correo.cl ','password':'unaClaveSegura'}
    assert client.post('/api/auth/register',json=account).status_code==201
    assert client.post('/api/auth/register',json=account).status_code==409
    assert client.get('/api/auth/me').json() is None
    response=client.post('/api/auth/login',json={'email':account['email'],'password':account['password']})
    assert response.status_code==200
    assert 'HttpOnly' in response.headers['set-cookie']
    assert client.get('/api/auth/me').json()['role']=='customer'
    with database.connect() as db:
        assert db.execute("SELECT password FROM users WHERE email='felipe@correo.cl'").fetchone()[0]!=account['password']
    assert client.get('/api/admin/overview').status_code==403
    assert client.post('/api/auth/logout').status_code==200
    assert client.get('/api/orders').status_code==401

@pytest.mark.parametrize('field,value', [('email','bad'),('adult',False),('name',' '),('phone','123'),('address','x')])
def test_order_validation(client,field,value):
    payload=order();payload[field]=value
    assert client.post('/api/orders',json=payload).status_code==422
    assert client.get('/api/products').json()[0]['stock']==24

@pytest.mark.parametrize('quantity',[0,-1,100,1.5,True,'2'])
def test_quantity_validation(client,quantity):
    assert client.post('/api/orders',json=order(quantity=quantity)).status_code==422

def test_price_and_stock_authoritative_and_retry(client):
    payload=order()
    result=client.post('/api/orders',json=payload)
    assert result.status_code==201
    saved=result.json()
    assert saved['total']==21980 and saved['status']=='Pendiente de pago'
    assert client.get('/api/products').json()[0]['stock']==22
    assert client.post('/api/orders',json=payload).json()['id']==saved['id']
    assert client.get('/api/products').json()[0]['stock']==22
    changed=order(quantity=3)
    assert client.post('/api/orders',json=changed).status_code==409
    assert client.post('/api/orders',json=order(key='test-pedido-000002',quantity=23)).status_code==409
    forged=order(key='test-pedido-000003');forged['total']=1
    assert client.post('/api/orders',json=forged).status_code==422
    code=saved['id']
    assert client.post(f'/api/orders/{code}/lookup',json={'email':'otro@correo.cl'}).status_code==404
    lookup=client.post(f'/api/orders/{code}/lookup',json={'email':payload['email']}).json()
    assert lookup['total']==21980 and 'phone' not in lookup and 'address' not in lookup

def test_transaction_rolls_back_all_items(client):
    payload=order();payload['items'].append({'product_id':2,'quantity':99})
    assert client.post('/api/orders',json=payload).status_code==409
    assert client.get('/api/products').json()[0]['stock']==24
    payload['items']=[{'product_id':1,'quantity':1},{'product_id':1,'quantity':1}]
    assert client.post('/api/orders',json=payload).status_code==422

def test_concurrent_checkout_cannot_oversell(client):
    def buy(index):
        return client.post('/api/orders',json=order(key=f'concurrent-pedido-{index}',quantity=20)).status_code
    with ThreadPoolExecutor(max_workers=2) as pool:
        statuses=list(pool.map(buy,range(2)))
    assert sorted(statuses)==[201,409]
    assert client.get('/api/products').json()[0]['stock']==4

def test_own_order_isolation(client):
    for name in ['uno','dos']:
        client.post('/api/auth/register',json={'name':name,'email':f'{name}@correo.cl','password':'unaClaveSegura'})
    client.post('/api/auth/login',json={'email':'uno@correo.cl','password':'unaClaveSegura'})
    client.post('/api/orders',json=order())
    assert len(client.get('/api/orders').json())==1
    client.post('/api/auth/logout')
    client.post('/api/auth/login',json={'email':'dos@correo.cl','password':'unaClaveSegura'})
    assert client.get('/api/orders').json()==[]

def test_admin_status_rules_and_stock_restoration(client):
    code=client.post('/api/orders',json=order()).json()['id']
    assert client.patch('/api/admin/products/1',json={'stock':5,'price':10000}).status_code==401
    admin_login(client)
    assert len(client.get('/api/admin/overview').json()['orders'])==1
    assert client.patch(f'/api/admin/orders/{code}',json={'status':'Entregado'}).status_code==409
    assert client.patch(f'/api/admin/orders/{code}',json={'status':'Cancelado'}).status_code==200
    assert client.get('/api/products').json()[0]['stock']==24
    assert client.patch(f'/api/admin/orders/{code}',json={'status':'Cancelado'}).status_code==409
    assert client.get('/api/products').json()[0]['stock']==24
    assert client.patch('/api/admin/products/1',json={'stock':5,'price':10000}).status_code==200
    assert client.get('/api/products').json()[0]['price']==10000

def test_security_and_newsletter(client):
    assert client.post('/api/newsletter',json={'email':'felipe@correo.cl'},headers={'Origin':'https://otro.cl'}).status_code==403
    for _ in range(2):
        assert client.post('/api/newsletter',json={'email':'felipe@correo.cl'}).status_code==201
    with database.connect() as db:
        assert db.execute('SELECT count(*) FROM subscribers').fetchone()[0]==1
    assert client.request('DELETE','/api/newsletter',json={'email':'felipe@correo.cl'}).status_code==200
    with database.connect() as db:
        assert db.execute('SELECT count(*) FROM subscribers').fetchone()[0]==0
    for _ in range(10):
        assert client.post('/api/auth/login',json={'email':'x@correo.cl','password':'incorrecta'}).status_code==401
    assert client.post('/api/auth/login',json={'email':'x@correo.cl','password':'incorrecta'}).status_code==429
    assert "default-src 'self'" in client.get('/').headers['content-security-policy']


def test_legacy_links_and_unknown_page(client):
    response=client.get('/B04_catalogo.html',follow_redirects=False)
    assert response.status_code==307 and response.headers['location']=='/#catalogo'
    assert client.get('/archivo-inexistente.html').status_code==404


def test_seed_preserves_inventory_and_prices(client):
    admin_login(client)
    client.patch('/api/admin/products/4',json={'price':15000,'stock':3})
    database.initialize()
    product=next(p for p in client.get('/api/products').json() if p['id']==4)
    assert product['price']==15000 and product['stock']==3
    assert product['winery']=='Ventisquero'


def test_original_labels_gain_images_without_resetting_data(client):
    from app.database import ROOT
    import json
    catalog = json.loads((ROOT / 'base-de-datos/catalogo.json').read_text())
    with database.connect() as db:
        db.execute("UPDATE products SET name='Cabernet Sauvignon',price=12345,stock=7 WHERE id=1")
    database.initialize()
    original = next(p for p in client.get('/api/products').json() if p['id']==1)
    assert original['name']==catalog[0]['name']
    assert original['price']==12345 and original['stock']==7
    assert original['image'] and client.get(original['image']).status_code==200
    database.initialize()
    assert len(client.get('/api/products').json())==38
