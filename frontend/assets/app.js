'use strict';
const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
const money = value => new Intl.NumberFormat('es-CL', {style:'currency',currency:'CLP',maximumFractionDigits:0}).format(value);
const esc = value => String(value ?? '').replace(/[&<>"']/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
let products = [], user = null, filter = 'Todos', cart = {}, toastTimer, requestKey = null;
try { const saved = JSON.parse(localStorage.getItem('vina-cart') || '{}'); if (saved && typeof saved === 'object' && !Array.isArray(saved)) cart = Object.fromEntries(Object.entries(saved).filter(([id,qty]) => /^\d+$/.test(id) && Number.isInteger(qty) && qty > 0 && qty <= 99)); } catch {}
async function api(path, options = {}) {
  let response;
  try { response = await fetch(`/api${path}`, {...options, headers:{'Content-Type':'application/json',...options.headers}}); }
  catch { throw new Error('No se pudo conectar con la tienda. Comprueba tu conexión y vuelve a intentar.'); }
  let data;
  try { data = await response.json(); } catch { throw new Error('La tienda no respondió correctamente. Vuelve a intentar.'); }
  if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Revisa los datos del formulario y vuelve a intentar.');
  return data;
}
function toast(message) { $('#toast').textContent = message; $('#toast').classList.add('visible'); clearTimeout(toastTimer); toastTimer = setTimeout(() => $('#toast').classList.remove('visible'), 3500); }
function message(form, text, error = false) { const el = $('.form-message',form); el.textContent = text; el.classList.toggle('error',error); }
async function submit(form, action) { const btn = $('button[type=submit]',form); if (btn.disabled) return; btn.disabled = true; message(form,'Guardando…'); try { await action(); } catch(error) { message(form,error.message,true); } finally { btn.disabled = false; } }
function openDialog(id) { const dialog = $(id); if (!dialog.open) dialog.showModal(); }
$$('[data-close]').forEach(button => button.addEventListener('click', () => button.closest('dialog').close()));
$$('dialog').forEach(dialog => dialog.addEventListener('click', event => { if (event.target === dialog) {const rect = dialog.getBoundingClientRect(); if (event.clientX < rect.left || event.clientX > rect.right || event.clientY < rect.top || event.clientY > rect.bottom) dialog.close();} }));
function saveCart() {
  requestKey = null;
  try { localStorage.setItem('vina-cart',JSON.stringify(cart)); } catch { toast('El navegador no permite guardar el carrito al cerrar esta página.'); }
  $('#cart-count').textContent = Object.values(cart).reduce((sum,n) => sum+n,0);
}
function cartLines() { return Object.entries(cart).map(([id,quantity]) => ({product:products.find(p => p.id === Number(id)),quantity})).filter(x=>x.product); }
function cartTotal() { return cartLines().reduce((sum,{product,quantity}) => sum+product.price*quantity,0); }
function add(id) {
  const p = products.find(p=>p.id===id); if (!p) return;
  if ((cart[id]||0) >= Math.min(p.stock,99)) {toast('Ya tienes el máximo disponible de este vino.');return;}
  cart[id]=(cart[id]||0)+1;saveCart();renderCart();toast(`${p.name} agregado al carrito.`);
}
let favorites = [];
try { const stored = JSON.parse(localStorage.getItem('vina-favorites') || '[]'); if (Array.isArray(stored)) favorites=stored.filter(Number.isInteger); } catch {}
function productImage(p, className='') { return p.image ? `<img class="${className}" src="${esc(p.image)}" alt="${esc(p.winery)} ${esc(p.name)} · ${esc(p.grape)}" loading="lazy" width="400" height="520">` : `<div class="original-label"><span>Viña Urbana</span><strong>${esc(p.name)}</strong><span>Selección original · Foto pendiente</span></div>`; }
function renderProducts() {
  const query = $('#search').value.toLocaleLowerCase('es').trim(), region=$('#region').value, budget=$('#budget').value;
  let shown = products.filter(p => (filter==='Todos'||p.type===filter) && `${p.name} ${p.type} ${p.winery} ${p.grape} ${p.region}`.toLocaleLowerCase('es').includes(query) && (!region||p.region===region) && (!budget||(budget==='premium'?p.price>30000:p.price<=Number(budget))) && (!$('#available').checked||p.stock>0) && (!$('#favorites-only').checked||favorites.includes(p.id)));
  const sort = $('#sort').value;
  if (sort!=='default') shown.sort((a,b) => sort==='asc'?a.price-b.price:b.price-a.price);
  else shown.sort((a,b)=>Number(!!b.featured)-Number(!!a.featured) || Number(!!b.image)-Number(!!a.image) || a.id-b.id);
  $('#catalog-status').textContent = `${shown.length} ${shown.length===1?'etiqueta':'etiquetas'} en tu selección`;
  $('#products').innerHTML = shown.length ? shown.map(p=>`<article class="product"><div class="product-art"><button class="image-detail" data-detail="${p.id}" aria-label="Ver ${esc(p.name)}">${productImage(p)}</button><button class="favorite" data-favorite="${p.id}" aria-label="${favorites.includes(p.id)?'Quitar de':'Guardar en'} favoritos: ${esc(p.name)}" aria-pressed="${favorites.includes(p.id)}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1.1-1.1a5.5 5.5 0 0 0-7.8 7.8L12 21l8.8-8.6a5.5 5.5 0 0 0 0-7.8Z"/></svg></button>${p.stock===0?'<span class="sold-out">Agotado</span>':''}</div><div class="product-info"><p class="winery">${esc(p.winery)} · ${esc(p.type)}</p><h3><button class="name-detail" data-detail="${p.id}">${esc(p.name)}</button></h3><p class="grape">${esc(p.grape)} · ${esc(p.volume)}</p><p class="wine-description">${esc(p.description)}</p><div class="product-bottom"><span class="price">${money(p.price)}</span><span class="stock">${p.stock ? `${p.stock} en stock`:'Sin stock'}</span></div><div class="product-actions"><button class="button" data-add="${p.id}" ${p.stock?'':'disabled'}>${p.stock?'Agregar al carrito':'Agotado'}</button><button class="text-button" data-detail="${p.id}" aria-label="Ver ficha de ${esc(p.name)}">Ver ficha</button></div></div></article>`).join('') : '<div class="no-results"><h3>Una búsqueda, nuevas posibilidades.</h3><p>No hay etiquetas con esta combinación. Cambia los filtros o limpia la selección para ver toda la cava.</p></div>';
}
async function loadProducts() { products = await api('/products'); for (const id of Object.keys(cart)) if (!products.some(p=>p.id===Number(id))) delete cart[id]; saveCart(); const selected=$('#region').value; $('#region').innerHTML='<option value="">Todos los valles</option>'+[...new Set(products.map(p=>p.region))].sort().map(r=>`<option value="${esc(r)}">${esc(r)}</option>`).join(''); $('#region').value=selected; renderProducts(); }
$('#products').addEventListener('click',event=>{
  const addButton=event.target.closest('[data-add]'), detailButton=event.target.closest('[data-detail]');
  const favoriteButton=event.target.closest('[data-favorite]');
  if(favoriteButton) {const id=Number(favoriteButton.dataset.favorite);favorites=favorites.includes(id)?favorites.filter(x=>x!==id):[...favorites,id];try{localStorage.setItem('vina-favorites',JSON.stringify(favorites));}catch{toast('No se pudieron guardar tus favoritos.');}renderProducts();}
  if(addButton) add(Number(addButton.dataset.add));
  if(detailButton) {
    const p=products.find(p=>p.id===Number(detailButton.dataset.detail));
    $('#detail-title').textContent=p.name;
    $('#detail-content').innerHTML=`<div class="detail-layout"><div class="detail-image">${productImage(p)}</div><div><p class="winery">${esc(p.winery)}</p><p>${esc(p.description)}</p><dl class="wine-specs"><div><dt>Cepa</dt><dd>${esc(p.grape)}</dd></div><div><dt>Origen</dt><dd>${esc(p.region)}</dd></div><div><dt>Formato</dt><dd>${esc(p.volume)}</dd></div><div><dt>Servicio sugerido</dt><dd>${esc(p.temperature)}</dd></div></dl><div class="detail-meta"><h3>A la mesa con…</h3><p>${esc(p.pairing)}</p></div><div class="product-bottom"><span class="price">${money(p.price)}</span><span>${p.stock} en stock</span></div><button class="button" id="detail-add" ${p.stock?'':'disabled'}>Agregar al carrito</button><p class="small-note">Precio e inventario de demostración. Cosecha y graduación por confirmar.${p.source?` <a href="${esc(p.source)}" target="_blank" rel="noopener">Ficha de referencia y fotografía</a>.`:''} Maridaje y servicio: sugerencias editoriales.</p></div></div>`;
    $('#detail-add').onclick=()=>add(p.id);openDialog('#detail-dialog');
  }
});
$$('[data-filter]').forEach(button=>button.addEventListener('click',()=>{filter=button.dataset.filter;$$('[data-filter]').forEach(b=>{b.classList.toggle('active',b===button);b.setAttribute('aria-pressed',String(b===button));});renderProducts();}));
$('#search').addEventListener('input',renderProducts);$('#sort').addEventListener('change',renderProducts);
function renderCart() {
  const lines=cartLines();
  if(!lines.length) {$('#cart-content').innerHTML='<div class="empty"><h3>La próxima botella te espera.</h3><p>Explora la carta y agrega tus vinos favoritos.</p><button class="button" id="explore-cart">Explorar los vinos</button></div>';$('#explore-cart').onclick=()=>{$('#cart-dialog').close();location.hash='catalogo';};return;}
  const invalid = lines.some(({product:p,quantity})=>quantity>p.stock);
  $('#cart-content').innerHTML=lines.map(({product:p,quantity})=>`<div class="cart-line"><div class="cart-line-top"><h3>${esc(p.name)}</h3><span class="price">${money(p.price*quantity)}</span></div><p>${money(p.price)} por unidad</p>${quantity>p.stock?`<p class="form-message error">Quedan ${p.stock} unidades. Ajusta la cantidad para continuar.</p>`:''}<div class="quantity"><button data-qty="${p.id}" data-delta="-1" aria-label="Quitar una unidad de ${esc(p.name)}">−</button><span>${quantity}</span><button data-qty="${p.id}" data-delta="1" aria-label="Agregar una unidad de ${esc(p.name)}" ${quantity>=Math.min(p.stock,99)?'disabled':''}>+</button><button class="remove" data-remove="${p.id}">Eliminar</button></div></div>`).join('')+`<div class="total-line"><span>Subtotal</span><span>${money(cartTotal())}</span></div><p>Solo productos. Costo y condiciones de despacho por acordar antes del pago.</p><button class="button cart-checkout" id="checkout-button" ${invalid?'disabled':''}>Continuar con el pedido</button>`;
  $('#checkout-button').onclick=()=>{
    $('#cart-dialog').close();$('#checkout-total').textContent=`Subtotal de productos: ${money(cartTotal())}`;
    if(user){$('#checkout-form [name=name]').value=user.name;$('#checkout-form [name=email]').value=user.email;}
    message($('#checkout-form'),'');openDialog('#checkout-dialog');
  };
}
$('#cart-content').addEventListener('click',event=>{
  const qty=event.target.closest('[data-qty]'),remove=event.target.closest('[data-remove]');
  if(qty){const id=Number(qty.dataset.qty),p=products.find(p=>p.id===id),next=(cart[id]||0)+Number(qty.dataset.delta);if(next<=0)delete cart[id];else if(Number(qty.dataset.delta)<0||next<=Math.min(p.stock,99))cart[id]=next;saveCart();renderCart();}
  if(remove){delete cart[remove.dataset.remove];saveCart();renderCart();}
});
$('#cart-button').onclick=()=>{renderCart();openDialog('#cart-dialog');};
function orderMarkup(order) {
  return `<article class="order-entry"><h3>${esc(order.id)}</h3><p>${esc(order.status)} · ${new Date(order.created).toLocaleDateString('es-CL')}</p><ul>${order.items.map(i=>`<li>${i.quantity} × ${esc(i.name)} · ${money(i.price*i.quantity)}</li>`).join('')}</ul><p><strong>Total de productos: ${money(order.total)}</strong></p><p>Despacho por acordar. Este comprobante no es una boleta tributaria ni acredita un pago.</p></article>`;
}
$('#checkout-form').addEventListener('input',()=>{requestKey=null;});
$('#checkout-form').addEventListener('submit',event=>{event.preventDefault();const form=event.currentTarget;submit(form,async()=>{
  if(!cartLines().length)throw new Error('El carrito está vacío. Agrega un vino antes de continuar.');
  const fields=Object.fromEntries(new FormData(form)); requestKey ||= crypto.randomUUID();
  const payload={name:fields.name.trim(),email:fields.email.trim(),phone:fields.phone.trim(),address:fields.address.trim(),adult:fields.adult==='on',items:cartLines().map(({product,quantity})=>({product_id:product.id,quantity})),idempotency_key:requestKey};
  const result=await api('/orders',{method:'POST',body:JSON.stringify(payload)});
  // Keep the confirmation visible even if a subsequent catalog refresh fails.
  const snapshot={...result,created:new Date().toISOString(),items:cartLines().map(({product:p,quantity})=>({name:p.name,price:p.price,quantity})),total:result.total??cartTotal()};
  cart={};saveCart();form.reset();$('#checkout-dialog').close();
  $('#confirmation-content').innerHTML=`<p>Guarda este código y tu correo para consultar el estado. El pedido todavía no está pagado.</p><p class="order-code">${esc(result.id)}</p>${orderMarkup(snapshot)}<button class="button print-button" id="print-order">Imprimir comprobante</button>`;
  $('#print-order').onclick=()=>window.print();openDialog('#confirmation-dialog');
  try{await loadProducts();}catch{toast('Pedido guardado. Recarga la carta para actualizar el stock.');}
});});
$('#tracking-form').addEventListener('submit',event=>{event.preventDefault();const form=event.currentTarget;submit(form,async()=>{
  $('#tracking-result').innerHTML='';const fields=Object.fromEntries(new FormData(form));
  const order=await api(`/orders/${encodeURIComponent(fields.code.trim())}/lookup`,{method:'POST',body:JSON.stringify({email:fields.email})});
  $('#tracking-result').innerHTML=`<div class="tracking-result">${orderMarkup(order)}</div>`;message(form,'Pedido encontrado.');
});});
$('#newsletter-form').addEventListener('submit',event=>{event.preventDefault();const form=event.currentTarget;submit(form,async()=>{const result=await api('/newsletter',{method:'POST',body:JSON.stringify({email:form.elements.email.value})});message(form,result.message);form.reset();});});
$('#unsubscribe').onclick=async()=>{const form=$('#newsletter-form');if(!form.elements.email.reportValidity())return;try{const result=await api('/newsletter',{method:'DELETE',body:JSON.stringify({email:form.elements.email.value})});message(form,result.message);}catch(error){message(form,error.message,true);}};
function updateAccountButton() {$('#account-button').textContent=user?user.name.split(' ')[0]:'Mi cuenta';}
function renderAuth(mode='login') {
  $('#account-title').textContent=mode==='login'?'Qué bueno verte.':'Tu cuenta en Viña Urbana';
  $('#account-content').innerHTML=`<div class="tabs"><button class="${mode==='login'?'selected':''}" data-mode="login">Iniciar sesión</button><button class="${mode==='register'?'selected':''}" data-mode="register">Crear cuenta</button></div><form id="auth-form">${mode==='register'?'<label>Tu nombre<input name="name" required minlength="2" maxlength="100" autocomplete="name"></label>':''}<label>Correo electrónico<input name="email" type="email" required maxlength="254" autocomplete="email"></label><label>Contraseña<input name="password" type="password" required minlength="8" maxlength="128" autocomplete="${mode==='register'?'new-password':'current-password'}" aria-describedby="password-help"></label><p id="password-help">Al menos 8 caracteres.</p><button type="submit" class="button">${mode==='login'?'Iniciar sesión':'Crear cuenta'}</button><p class="form-message" role="status"></p></form><p>La recuperación por correo aún no está habilitada. No se envían mensajes automáticos desde esta versión.</p>`;
  $$('[data-mode]',$('#account-content')).forEach(b=>b.onclick=()=>renderAuth(b.dataset.mode));
  $('#auth-form').onsubmit=event=>{event.preventDefault();const form=event.currentTarget;submit(form,async()=>{
    const data=Object.fromEntries(new FormData(form));
    if(mode==='register'){await api('/auth/register',{method:'POST',body:JSON.stringify(data)});renderAuth('login');message($('#auth-form'),'Cuenta creada. Inicia sesión para continuar.');}
    else{user=await api('/auth/login',{method:'POST',body:JSON.stringify(data)});updateAccountButton();await renderAccount();}
  });};
}
async function renderAccount() {
  if(!user){renderAuth();return;}
  $('#account-title').textContent=`Hola, ${user.name.split(' ')[0]}.`;
  $('#account-content').innerHTML=`<p>${esc(user.email)}</p><div class="inline-actions"><button class="text-button" id="logout">Cerrar sesión</button>${user.role==='admin'?'<button class="button" id="open-admin">Administrar tienda</button>':''}</div><div class="account-orders"><h3>Tus pedidos</h3><div id="account-orders"><p class="loading">Cargando pedidos…</p></div></div>`;
  $('#logout').onclick=async()=>{try{await api('/auth/logout',{method:'POST'});user=null;updateAccountButton();renderAuth();}catch(error){toast(error.message);}};
  if($('#open-admin'))$('#open-admin').onclick=()=>{$('#account-dialog').close();openAdmin();};
  try{const orders=await api('/orders');if($('#account-orders'))$('#account-orders').innerHTML=orders.length?orders.map(orderMarkup).join(''):'<p>Aún no tienes pedidos asociados a esta cuenta.</p>';}catch(error){if($('#account-orders'))$('#account-orders').textContent=error.message;}
}
$('#account-button').onclick=()=>{renderAccount();openDialog('#account-dialog');};
const transitions={'Pendiente de pago':['Pagado','Cancelado'],'Pagado':['En preparación','Cancelado'],'En preparación':['Despachado','Cancelado'],'Despachado':['Entregado'],'Entregado':[],'Cancelado':[]};
async function openAdmin(){
  if(!user||user.role!=='admin'){renderAccount();openDialog('#account-dialog');toast('Inicia sesión con una cuenta administradora.');return;}
  openDialog('#admin-dialog');$('#admin-content').innerHTML='<p>Cargando la tienda…</p>';
  try{
    const data=await api('/admin/overview');const paid=data.orders.filter(o=>['Pagado','En preparación','Despachado','Entregado'].includes(o.status)).reduce((s,o)=>s+o.total,0);
    $('#admin-content').innerHTML=`<div class="admin-stats"><span>${data.orders.length} pedidos</span><span>${data.customers} cuentas de clientes</span><span>${money(paid)} en productos con pago confirmado</span></div><h3>Productos y existencias</h3><p>Inventario inicial de demostración. Ajusta existencias y precios antes de recibir pedidos reales.</p><div class="admin-products">${data.products.map(p=>`<form class="admin-product" data-product-id="${p.id}"><h3>${esc(p.name)}</h3><label>Precio CLP<input type="number" name="price" min="1" max="10000000" step="1" value="${p.price}" required></label><label>Stock<input type="number" name="stock" min="0" max="100000" step="1" value="${p.stock}" required></label><button class="button" type="submit">Guardar</button><p class="form-message" role="status"></p></form>`).join('')}</div><h3>Pedidos</h3><p>Confirma un pago solo después de verificarlo fuera de la plataforma.</p><button id="export-orders" class="text-button">Exportar pedidos a CSV</button><div class="admin-orders">${data.orders.length?data.orders.map(o=>`<div>${orderMarkup(o)}<p>${esc(o.name)} · ${esc(o.email)} · ${esc(o.phone)}<br>${esc(o.address)}</p>${transitions[o.status].length?`<form class="admin-status" data-order-id="${esc(o.id)}"><label>Nuevo estado<select name="status">${transitions[o.status].map(s=>`<option>${esc(s)}</option>`).join('')}</select></label><button class="button" type="submit">Actualizar</button><p class="form-message" role="status"></p></form>`:''}</div>`).join(''):'<p>No hay pedidos todavía.</p>'}</div>`;
    $$('.admin-product').forEach(form=>form.onsubmit=event=>{event.preventDefault();submit(form,async()=>{await api(`/admin/products/${form.dataset.productId}`,{method:'PATCH',body:JSON.stringify({price:Number(form.elements.price.value),stock:Number(form.elements.stock.value)})});message(form,'Producto actualizado.');await loadProducts();});});
    $$('.admin-status').forEach(form=>form.onsubmit=event=>{event.preventDefault();submit(form,async()=>{await api(`/admin/orders/${encodeURIComponent(form.dataset.orderId)}`,{method:'PATCH',body:JSON.stringify({status:form.elements.status.value})});await openAdmin();await loadProducts();});});
    $('#export-orders').onclick=()=>{
      const safe=value=>`"${String(value??'').replace(/^[=+@\-\t\r]/,"'$&").replace(/"/g,'""')}"`;
      const rows=[['Código','Fecha','Cliente','Correo','Total productos','Estado'],...data.orders.map(o=>[o.id,o.created,o.name,o.email,o.total,o.status])];
      const url=URL.createObjectURL(new Blob(['\uFEFF'+rows.map(row=>row.map(safe).join(';')).join('\r\n')],{type:'text/csv;charset=utf-8'}));const a=document.createElement('a');a.href=url;a.download='pedidos-vina-urbana.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
    };
  }catch(error){$('#admin-content').textContent=error.message;}
}
$('#admin-button').onclick=openAdmin;
async function boot(){
  $('#cart-count').textContent=Object.values(cart).reduce((s,n)=>s+n,0);
  const results=await Promise.allSettled([loadProducts(),api('/auth/me')]);
  if(results[0].status==='rejected'){$('#catalog-status').textContent=results[0].reason.message;$('#products').innerHTML='<button class="button" id="retry-products">Volver a cargar la carta</button>';$('#retry-products').onclick=boot;}
  if(results[1].status==='fulfilled'){user=results[1].value;updateAccountButton();}
  if(location.hash==='#cuenta'){renderAccount();openDialog('#account-dialog');}
  if(location.hash==='#carrito'){renderCart();openDialog('#cart-dialog');}
  if(location.hash==='#administracion')openAdmin();
}
boot();

function setCategory(category) {
 filter=category;
 $$('[data-filter]').forEach(b=>{b.classList.toggle('active',b.dataset.filter===category);b.setAttribute('aria-pressed',String(b.dataset.filter===category));});
 renderProducts();
}
$$('[data-category]').forEach(a=>a.addEventListener('click',()=>{resetFilters();setCategory(a.dataset.category);}));
['#region','#budget','#available','#favorites-only'].forEach(id=>$(id).addEventListener('change',renderProducts));
function resetFilters(){ $('#search').value='';$('#region').value='';$('#budget').value='';$('#available').checked=false;$('#favorites-only').checked=false;$('#sort').value='default';setCategory('Todos'); }
$('#reset-filters').addEventListener('click',resetFilters);
$('#pairing-button').addEventListener('click',()=>{resetFilters();setCategory($('#pairing-choice').value);$('#available').checked=true;renderProducts();location.hash='catalogo';toast('Una selección para acompañar tu mesa.');});
if(!matchMedia('(prefers-reduced-motion: reduce)').matches){
 const observer=new IntersectionObserver(entries=>entries.forEach(entry=>{if(entry.isIntersecting){entry.target.classList.add('reveal-in');observer.unobserve(entry.target);}}),{threshold:.12});
 $$('.section-heading, .collection-links>a, .pairing>div, .journal>div, .about>*, .tracking>*, .newsletter>*').forEach(el=>observer.observe(el));
}

$$('[data-footer-info]').forEach(button=>button.addEventListener('click',()=>{
 const detail=document.getElementById(button.dataset.footerInfo);
 detail.open=true;detail.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth',block:'center'});
 $('summary',detail).focus({preventScroll:true});
}));
$('#footer-search').addEventListener('click',()=>{setTimeout(()=>$('#search').focus({preventScroll:true}),0);});
