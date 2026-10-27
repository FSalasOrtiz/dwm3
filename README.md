# Viña Urbana · Tienda de vinos

Continuación del proyecto original [Proyecto — Tienda Vinos](https://github.com/FSalasOrtiz/Proyecto---Tienda-Vinos). Conserva su marca, HTML/JavaScript y FastAPI, y conecta las pantallas con persistencia, autenticación y pedidos. Precios en pesos chilenos.

## Ejecutar

Requiere Python 3.11 o superior. Verificado con Python 3.14. No requiere Node, compilación frontend ni un servidor de base de datos.

Desde la raíz del proyecto:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
uvicorn app.main:app --app-dir backend --reload --host 127.0.0.1 --port 8000
```

Abrir **http://127.0.0.1:8000**. La aplicación sirve el frontend y la API desde el mismo origen. No abrir el HTML directamente ni usar Live Server: necesita los endpoints de FastAPI. Documentación de la API en `/docs` y salud en `/health`. La base se crea automáticamente al iniciar.

## Estructura

```text
frontend/
  index.html              Tienda integrada
  assets/                 CSS, JavaScript, fuentes y logo local
  legacy/                 Las 26 pantallas HTML originales, como referencia
backend/
  app/main.py             API y servidor de archivos
  app/database.py         Conexión e inicialización SQLite
  tests/test_store.py     Pruebas de integración con base temporal
  legacy/                 Backend MongoDB original, sin ejecutar
  .env.example            Configuración opcional
base-de-datos/
  schema.sql              Tablas y restricciones
  catalogo.json           Productos iniciales
  backup.py               Respaldo SQLite consistente
  tienda.sqlite3          Datos locales, excluidos de Git
```

El original estaba repartido en archivos sueltos y `backend_tienda_vinos`. Se reorganizó en las tres carpetas solicitadas. El backend original importaba rutas de productos y pedidos inexistentes y requería MongoDB. Se adoptó SQLite para poder ejecutar el proyecto completo sin infraestructura externa; el original permanece en `backend/legacy`, sin exposición HTTP. Las pantallas antiguas son referencia histórica, no el frontend activo.

## Funcionalidades

- Catálogo obtenido desde la API; búsqueda, filtros de tintos/blancos y orden por precio.
- Detalle por producto, descripción, maridaje y disponibilidad.
- Carrito persistente en el navegador, cantidades, eliminación y subtotal.
- Pedido como invitado o usuario; mayoría de edad y datos de entrega.
- Validación de precios y stock en servidor; transacción atómica y protección contra pedidos duplicados por reintentos.
- Comprobante imprimible **no tributario**; código de seguimiento y consulta con correo, sin exponer teléfono o dirección en el seguimiento público.
- Registro, sesión con cookie HttpOnly, cierre de sesión e historial privado.
- Administración de precios y stock, revisión de pedidos y actualización controlada de estados.
- Cancelación que devuelve existencias una sola vez; exportación CSV de pedidos.
- Registro y baja de correos para novedades, sin servicio de envío configurado.
- Diseño responsive, controles por teclado, diálogos nativos, estados de carga/error, etiquetas accesibles y reducción de movimiento.

## Cuenta administradora

No se distribuye una contraseña ni se habilita registro público de administradores. Para crear la primera cuenta:

```bash
cp backend/.env.example backend/.env
```

Editar `backend/.env` y definir `ADMIN_EMAIL` y una `ADMIN_PASSWORD` única de al menos 12 caracteres. Iniciar:

```bash
uvicorn app.main:app --app-dir backend --env-file backend/.env --reload --host 127.0.0.1 --port 8000
```

Luego usar **Mi cuenta → Iniciar sesión** y **Administrar tienda**, o el enlace Administración del pie. Las variables crean una cuenta solo si el correo no existe; no cambian contraseñas ni elevan una cuenta de cliente existente. Tras crear la cuenta se pueden retirar las credenciales de la configuración.

`DATABASE_PATH` permite elegir otra ruta SQLite. `COOKIE_SECURE=1` exige HTTPS para las cookies al desplegar. En desarrollo HTTP usar `0`. Las contraseñas se guardan con scrypt, nunca en texto plano; los tokens de sesión se guardan con SHA-256 y caducan a las 24 horas. Se aplican controles de origen y permisos en el servidor. El límite de intentos de login es por proceso; para varios workers debe complementarse con limitación en proxy/infraestructura.

## Datos iniciales y operaciones

Los tres nombres, descripciones y precios se recuperaron del original: Cabernet Sauvignon $10.990, Merlot Reserva $8.990 y Chardonnay $9.490. **Stock inicial, maridajes adicionales y cuentas de prueba de los tests son demostrativos.** No hay fotografías de etiquetas ni datos confirmados de origen, cosecha o volumen. El catálogo no inventa esos atributos.

El seed solo inserta productos que no existen: reiniciar **no** reinicia stock ni sobrescribe precios editados. Un pedido reserva/descuenta stock al registrarse. Los pendientes de pago no caducan automáticamente: administración debe cancelar los abandonados para liberar existencias.

Estados permitidos:

```text
Pendiente de pago → Pagado → En preparación → Despachado → Entregado
         ↓            ↓            ↓
      Cancelado    Cancelado    Cancelado
```

Confirmar `Pagado` requiere comprobar el pago por un medio externo. Cancelar un pedido pagado no ejecuta un reembolso bancario; debe gestionarse externamente. El subtotal incluye solo productos; no se afirma despacho gratuito.

## Respaldos

```bash
python base-de-datos/backup.py /ruta/segura/vina-urbana-2026-10-26.sqlite3
```

Usa la API de backup de SQLite, consistente incluso con el servidor funcionando. Rechaza destinos existentes. Los respaldos contienen datos personales: conservarlos en almacenamiento con permisos adecuados y fuera de Git. Para restaurar, detener el servidor y apuntar `DATABASE_PATH` a una copia del respaldo. No reemplazar una base activa.

## Verificación

```bash
pip install -r backend/requirements-dev.txt
pytest backend/tests -q
```

20 pruebas cubren autenticación, aislamiento entre cuentas, validación, permisos, precios, transacciones, reintentos, concurrencia sin sobreventa, cancelación, origen y suscripciones. Se ejecutó también el flujo en Chrome: búsqueda y filtros, persistencia del carrito, checkout, seguimiento, registro y login, administración, precio, cancelación, móvil y Escape.

## Para una apertura comercial

Esta entrega permite navegar y registrar/gestionar pedidos con persistencia. **No cobra dinero.** Faltan decisiones y recursos externos que no estaban en la solicitud ni el repositorio:

- Pasarela de pago, credenciales y webhooks verificables. No se recolectan números de tarjeta ni CVV.
- Cobertura, tarifa, proveedor y plazos de despacho; condiciones de cambios y devoluciones.
- Datos comerciales definitivos, fotografías, fichas verificadas e inventario real.
- Correo transaccional, recuperación de contraseña y envío de newsletter. El formulario solo guarda suscripciones.
- Emisión de documentos tributarios con un proveedor real; el comprobante no es una boleta.
- Identidad legal, contacto real, política de privacidad, conservación de datos y condiciones de venta aprobadas por el responsable de la tienda.
- Hosting HTTPS, respaldo programado y monitorización. No está publicado en internet.

No se mantienen los falsos mensajes de pago exitoso ni los contactos ficticios del prototipo. No se promete que estos pendientes estén resueltos.

## Diseño y assets

Aplicación de las guías impeccable, emil-design-eng y design-taste-frontend. Dirección de carta impresa (`page-is-the-object`), con marca original, tipografía Switzer local y una interfaz sin dependencias frontend. Ver `DESIGN.md`, `PRODUCT.md` y `frontend/assets/FONTS.md` para decisiones y procedencia.

El detalle de pruebas, comparación visual y excepciones del inspector está en [VALIDACION.md](VALIDACION.md).

## Cava ampliada · octubre 2026

El catálogo incluye 38 productos, todos con fotografía local. Se agregaron 20 etiquetas y se identificaron las tres entradas genéricas originales con vinos fotografiados. Ofrece tintos, blancos, rosados y espumantes, filtros combinables por estilo, origen, precio y existencias, búsqueda por viña/cepa/valle, favoritos persistentes, ficha técnica y un selector de maridajes. El journal incluye guías desplegables de servicio y conservación.

Los metadatos editoriales se leen de `base-de-datos/catalogo.json`; SQLite conserva la autoridad sobre precio, stock y disponibilidad. El inicio inserta únicamente productos ausentes, conservando cambios administrativos, pedidos y existencias previas. No se debe borrar la base para actualizar el catálogo.

**Contenido de demostración:** precios de referencia y existencias iniciales de ejemplo; no representan disponibilidad comercial real. Las recomendaciones de maridaje y servicio son editoriales. Cosechas, graduación y orígenes no confirmados se indican como pendientes. Las tres entradas originales ahora corresponden a Tributo Cabernet Sauvignon (Caliterra), Grey Merlot (Ventisquero) y Talinay Chardonnay (Tabalí); se conservan sus identificadores, precios y existencias. Las descripciones de pedidos anteriores no se modifican.

**Fotografías:** 38 imágenes comerciales descargadas del catálogo público de El Mundo del Vino para esta demostración local. No se afirma licencia de redistribución ni afiliación. La procedencia individual está en `frontend/assets/wines/credits.json`, enlazada desde el catálogo y las fichas. Para una publicación comercial, sustituir por material propio/autorizado o conseguir autorización de sus titulares. La fotografía Matetic conserva su atribución CC BY 2.0 de Winniepix. Referencias de navegación y contenido: https://elmundodelvino.cl/ y https://cav.cl/.
