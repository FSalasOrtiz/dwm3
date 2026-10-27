import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import time
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Literal
from urllib.parse import urlsplit

from fastapi import FastAPI, HTTPException, Request, Response, Depends
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator, ConfigDict
from app.database import ROOT, connect, initialize, catalog_metadata

COOKIE = 'vina_session'

def hash_password(password):
    salt = secrets.token_hex(16)
    result = hashlib.scrypt(password.encode(), salt=salt.encode(), n=16384, r=8, p=1).hex()
    return salt + ':' + result

def verify_password(password, stored):
    salt, expected = stored.split(':')
    actual = hashlib.scrypt(password.encode(), salt=salt.encode(), n=16384, r=8, p=1).hex()
    return hmac.compare_digest(actual, expected)

@asynccontextmanager
async def lifespan(app):
    initialize()
    email, password = os.getenv('ADMIN_EMAIL'), os.getenv('ADMIN_PASSWORD')
    if email and password:
        if len(password) < 12:
            raise RuntimeError('ADMIN_PASSWORD debe tener al menos 12 caracteres')
        with connect() as db:
            db.execute("INSERT OR IGNORE INTO users(name,email,password,role) VALUES(?,?,?,'admin')", ('Administración', email.lower().strip(), hash_password(password)))
    yield

app = FastAPI(title='API Viña Urbana', version='2.0', lifespan=lifespan)

@app.middleware('http')
async def security(request: Request, call_next):
    if request.method in ('POST','PATCH','PUT','DELETE'):
        origin = request.headers.get('origin')
        if origin and urlsplit(origin).netloc != request.headers.get('host'):
            return Response('Origen no permitido', status_code=403)
    response = await call_next(request)
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['Referrer-Policy'] = 'same-origin'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['Content-Security-Policy'] = "default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; font-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
    if request.url.path in ('/docs', '/redoc'):
        # FastAPI's generated documentation uses CDN bundles and inline bootstrap code.
        response.headers['Content-Security-Policy'] = "default-src 'self'; script-src 'self' https://cdn.jsdelivr.net 'unsafe-inline'; style-src 'self' https://cdn.jsdelivr.net https://fonts.googleapis.com 'unsafe-inline'; font-src 'self' https://fonts.gstatic.com; img-src 'self' data: https://fastapi.tiangolo.com; frame-ancestors 'none'; base-uri 'self'"
    if request.url.path.startswith('/api/'):
        response.headers['Cache-Control'] = 'no-store'
    return response

class StrictModel(BaseModel):
    model_config = ConfigDict(extra='forbid')

class EmailModel(StrictModel):
    email: str = Field(max_length=254)
    @field_validator('email')
    @classmethod
    def valid_email(cls, value):
        value = value.strip().lower()
        if value.count('@') != 1 or '.' not in value.split('@')[-1] or any(c.isspace() for c in value):
            raise ValueError('Ingresa un correo válido')
        return value

class Login(EmailModel):
    password: str = Field(min_length=8, max_length=128)

class Register(Login):
    name: str = Field(min_length=2, max_length=100)
    @field_validator('name')
    @classmethod
    def valid_name(cls, value):
        if len(value.strip()) < 2:
            raise ValueError('Ingresa tu nombre')
        return value.strip()

class Item(StrictModel):
    product_id: int = Field(gt=0, strict=True)
    quantity: int = Field(ge=1, le=99, strict=True)

class Order(EmailModel):
    name: str = Field(min_length=2, max_length=100)
    phone: str = Field(min_length=8, max_length=25)
    address: str = Field(min_length=8, max_length=300)
    adult: Literal[True]
    items: list[Item] = Field(min_length=1, max_length=30)
    idempotency_key: str = Field(min_length=16, max_length=100)
    @field_validator('name','phone','address')
    @classmethod
    def nonblank(cls, value):
        value = value.strip()
        if len(value) < 2:
            raise ValueError('Completa el campo con información válida')
        return value

class ProductEdit(StrictModel):
    price: int = Field(gt=0, le=10000000, strict=True)
    stock: int = Field(ge=0, le=100000, strict=True)

class StatusEdit(StrictModel):
    status: Literal['Pendiente de pago','Pagado','En preparación','Despachado','Entregado','Cancelado']

def current_user(request: Request):
    token = request.cookies.get(COOKIE)
    with connect() as db:
        row = db.execute('SELECT u.id,u.name,u.email,u.role FROM sessions s JOIN users u ON u.id=s.user_id WHERE s.token=? AND s.expires>?', (hashlib.sha256((token or '').encode()).hexdigest(), int(time.time()))).fetchone()
    return dict(row) if row else None

def require_user(user=Depends(current_user)):
    if not user:
        raise HTTPException(401, 'Inicia sesión para continuar')
    return user

def require_admin(user=Depends(require_user)):
    if user['role'] != 'admin':
        raise HTTPException(403, 'Acceso reservado a administración')
    return user

@app.get('/health')
def health():
    return {'status':'ok'}

@app.get('/api/products')
def products():
    with connect() as db:
        metadata = catalog_metadata()
        return [{**metadata.get(row['id'], {}), **dict(row)} for row in db.execute('SELECT * FROM products WHERE active=1 ORDER BY id')]

@app.post('/api/auth/register', status_code=201)
def register(data: Register):
    with connect() as db:
        try:
            db.execute('INSERT INTO users(name,email,password) VALUES(?,?,?)', (data.name, data.email, hash_password(data.password)))
        except sqlite3.IntegrityError:
            raise HTTPException(409, 'Este correo ya tiene una cuenta')
    return {'message':'Cuenta creada. Ya puedes iniciar sesión.'}

# Sliding window, bounded in memory; reverse proxy limits are required for multiple workers.
attempts = {}
@app.post('/api/auth/login')
def login(data: Login, request: Request, response: Response):
    key = request.client.host if request.client else 'local'
    now = time.time()
    for expired in [k for k,v in attempts.items() if not v or v[-1] < now-300]:
        attempts.pop(expired, None)
    recent = [t for t in attempts.get(key, []) if t > now-300]
    if len(recent) >= 10:
        raise HTTPException(429, 'Demasiados intentos. Espera cinco minutos.')
    attempts[key] = recent + [now]
    with connect() as db:
        user = db.execute('SELECT * FROM users WHERE email=?', (data.email,)).fetchone()
        if not user or not verify_password(data.password, user['password']):
            raise HTTPException(401, 'Correo o contraseña incorrectos')
        token = secrets.token_urlsafe(32)
        db.execute('DELETE FROM sessions WHERE expires<?', (int(now),))
        db.execute('INSERT INTO sessions VALUES(?,?,?)', (hashlib.sha256(token.encode()).hexdigest(), user['id'], int(now)+86400))
    attempts.pop(key, None)
    response.set_cookie(COOKIE, token, httponly=True, secure=os.getenv('COOKIE_SECURE')=='1', samesite='lax', max_age=86400)
    return {k:user[k] for k in ('id','name','email','role')}

@app.get('/api/auth/me')
def me(user=Depends(current_user)):
    return user

@app.post('/api/auth/logout')
def logout(request: Request, response: Response):
    with connect() as db:
        db.execute('DELETE FROM sessions WHERE token=?', (hashlib.sha256(request.cookies.get(COOKIE,'').encode()).hexdigest(),))
    response.delete_cookie(COOKIE)
    return {'message':'Sesión cerrada'}

@app.post('/api/orders', status_code=201)
def create_order(data: Order, user=Depends(current_user)):
    if len({i.product_id for i in data.items}) != len(data.items):
        raise HTTPException(422, 'No repitas productos en el pedido')
    # Bind retries to the complete request and the authenticated owner.
    request_hash = hashlib.sha256(json.dumps({'data':data.model_dump(), 'user_id':user['id'] if user else None}, sort_keys=True).encode()).hexdigest()
    with connect() as db:
        db.execute('BEGIN IMMEDIATE')
        previous = db.execute('SELECT id,request_hash,total,status FROM orders WHERE idempotency_key=?', (data.idempotency_key,)).fetchone()
        if previous:
            if previous['request_hash'] != request_hash:
                raise HTTPException(409, 'La solicitud cambió. Vuelve a intentar.')
            return {'id':previous['id'], 'status':previous['status'], 'total':previous['total']}
        total, lines = 0, []
        for item in data.items:
            p = db.execute('SELECT * FROM products WHERE id=? AND active=1', (item.product_id,)).fetchone()
            if not p or p['stock'] < item.quantity:
                raise HTTPException(409, 'Un producto no tiene suficiente stock. Revisa el carrito.')
            total += p['price'] * item.quantity
            lines.append((p, item.quantity))
        order_id = 'VU-' + secrets.token_hex(6).upper()
        db.execute('INSERT INTO orders(id,user_id,email,name,phone,address,total,created,idempotency_key,request_hash) VALUES(?,?,?,?,?,?,?,?,?,?)', (order_id, user['id'] if user else None, data.email, data.name, data.phone, data.address, total, datetime.now(timezone.utc).isoformat(), data.idempotency_key, request_hash))
        for p, qty in lines:
            db.execute('UPDATE products SET stock=stock-? WHERE id=?', (qty,p['id']))
            db.execute('INSERT INTO order_items VALUES(?,?,?,?,?)', (order_id,p['id'],p['name'],p['price'],qty))
    return {'id':order_id, 'status':'Pendiente de pago', 'total':total}

def order_view(db, row):
    result = dict(row)
    result.pop('idempotency_key',None)
    result.pop('request_hash',None)
    result['items'] = [dict(i) for i in db.execute('SELECT name,price,quantity FROM order_items WHERE order_id=?', (row['id'],))]
    return result

@app.get('/api/orders')
def my_orders(user=Depends(require_user)):
    with connect() as db:
        return [order_view(db,r) for r in db.execute('SELECT * FROM orders WHERE user_id=? ORDER BY created DESC', (user['id'],))]

@app.post('/api/orders/{order_id}/lookup')
def lookup(order_id: str, data: EmailModel):
    with connect() as db:
        row = db.execute('SELECT * FROM orders WHERE id=? AND email=?', (order_id.upper(),data.email)).fetchone()
        if not row:
            raise HTTPException(404, 'No encontramos un pedido con ese código y correo')
        result = order_view(db,row)
        # Guest tracking needs no delivery address, telephone or account identifier.
        for key in ('address','phone','user_id','email','name'):
            result.pop(key,None)
        return result

@app.post('/api/newsletter', status_code=201)
def newsletter(data: EmailModel):
    with connect() as db:
        db.execute('INSERT OR IGNORE INTO subscribers VALUES(?,?)', (data.email,datetime.now(timezone.utc).isoformat()))
    return {'message':'Correo registrado. Puedes solicitar la baja desde este mismo formulario.'}

@app.delete('/api/newsletter')
def unsubscribe(data: EmailModel):
    with connect() as db:
        db.execute('DELETE FROM subscribers WHERE email=?', (data.email,))
    return {'message':'Correo eliminado de la lista'}

@app.get('/api/admin/overview')
def overview(user=Depends(require_admin)):
    with connect() as db:
        return {'orders':[order_view(db,r) for r in db.execute('SELECT * FROM orders ORDER BY created DESC')], 'products':[dict(r) for r in db.execute('SELECT * FROM products ORDER BY id')], 'customers':db.execute("SELECT count(*) FROM users WHERE role='customer'").fetchone()[0]}

@app.patch('/api/admin/products/{product_id}')
def edit_product(product_id:int, data:ProductEdit, user=Depends(require_admin)):
    with connect() as db:
        if not db.execute('UPDATE products SET price=?,stock=? WHERE id=?', (data.price,data.stock,product_id)).rowcount:
            raise HTTPException(404,'Producto no encontrado')
    return {'message':'Producto actualizado'}

@app.patch('/api/admin/orders/{order_id}')
def edit_status(order_id:str, data:StatusEdit, user=Depends(require_admin)):
    allowed = {'Pendiente de pago':['Pagado','Cancelado'],'Pagado':['En preparación','Cancelado'],'En preparación':['Despachado','Cancelado'],'Despachado':['Entregado'],'Entregado':[],'Cancelado':[]}
    with connect() as db:
        db.execute('BEGIN IMMEDIATE')
        row = db.execute('SELECT status FROM orders WHERE id=?', (order_id,)).fetchone()
        if not row:
            raise HTTPException(404,'Pedido no encontrado')
        if data.status not in allowed[row['status']]:
            raise HTTPException(409,'Este cambio de estado no está permitido')
        db.execute('UPDATE orders SET status=? WHERE id=?', (data.status,order_id))
        if data.status == 'Cancelado':
            for item in db.execute('SELECT product_id,quantity FROM order_items WHERE order_id=?', (order_id,)):
                db.execute('UPDATE products SET stock=stock+? WHERE id=?', (item['quantity'],item['product_id']))
    return {'message':'Estado actualizado'}

@app.get('/')
def index():
    return FileResponse(ROOT / 'frontend/index.html')

@app.get('/index.html')
def old_index():
    return RedirectResponse('/')

app.mount('/assets', StaticFiles(directory=ROOT / 'frontend/assets'), name='assets')

# Preserve incoming links from the original standalone pages.
LEGACY_ROUTES = {
    'B01_registro.html':'/#cuenta', 'B02_login.html':'/#cuenta',
    'B03_recuperar.html':'/#cuenta', 'B04_catalogo.html':'/#catalogo',
    'B05_filtrar.html':'/#catalogo', 'B06_detalle.html':'/#catalogo',
    'B07_carro.html':'/#carrito', 'B08_pago.html':'/#carrito',
    'B09_boleta.html':'/#seguimiento', 'B10_confirmar_pedido.html':'/#seguimiento',
    'B11_seguimiento.html':'/#seguimiento', 'B12_notificaciones_automatica.html':'/#cuenta',
    'B13_reportes.html':'/#administracion', 'B14_top_productos.html':'/#administracion',
    'B15_clientes_frecuentes.html':'/#administracion', 'B16_interfaz.html':'/',
    'B17_responsive.html':'/', 'B18_usabilidad.html':'/',
    'B19_cifrado.html':'/#cuenta', 'B20_sesiones.html':'/#cuenta',
    'B21_backup.html':'/#administracion', 'B22_usuarios.html':'/#administracion',
    'B23_productos.html':'/#administracion', 'B24_contenidos.html':'/#administracion',
    'admin.html':'/#administracion',
}
@app.get('/{legacy_page}')
def legacy_redirect(legacy_page: str):
    if legacy_page not in LEGACY_ROUTES:
        raise HTTPException(404, 'Página no encontrada')
    return RedirectResponse(LEGACY_ROUTES[legacy_page])
