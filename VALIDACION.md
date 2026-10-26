# Verificación · 26 de octubre de 2026

## Funcionalidad

- `pytest backend/tests -q`: 20 pruebas aprobadas. Usa bases temporales independientes de la tienda local.
- Chrome real: 18 comprobaciones aprobadas de catálogo, filtro, búsqueda, carrito, cantidad, persistencia al recargar, pedido, carrito vaciado, seguimiento, registro, sesión, administración, precio, cancelación, anchura móvil, carrito móvil, Escape y ausencia de errores JavaScript.
- `node --check frontend/assets/app.js`: correcto.
- Lint de Taste Skill sobre HTML, CSS y JavaScript activos: cero errores y cero advertencias.
- Backup SQLite creado y abierto: `PRAGMA integrity_check` devuelve `ok` y se recuperan los tres productos.
- Python 3.14 produce advertencias de deprecación de FastAPI/Starlette conservados del stack original. No fallan las pruebas; actualizar estas dependencias requiere revisar compatibilidad.

## Revisión visual

Se revisaron capturas de escritorio (1440 px), tableta (768 px) y móvil (390 px). La revisión se hizo directamente con el navegador y el visor de capturas, sin un revisor independiente.

| Antes | Después | Motivo |
| --- | --- | --- |
| Navegación que desborda en móvil | Navegación en dos filas y carrito adaptado | Mantener todas las acciones accesibles |
| Tres imágenes de producto inexistentes | Entradas tipográficas explícitas y fotografía de contexto acreditada | Evitar imágenes rotas o productos ficticios |
| Título sin `h1` y bloque centrado con degradado | Un `h1` legible en dos líneas y carta de marca | Mejorar jerarquía y lectura |
| Catálogo y carrito desconectados | Filtros, detalle, stock y carrito persistente | Completar la selección de vinos |
| Pago simulado y mensaje de éxito ficticio | Pedido pendiente de pago con código y comprobante | Reflejar el estado real |

El inspector de Taste Skill se ejecuta con tres excepciones explícitas:

- `few-pictures`: no hay fotografías de productos reales. Se usa una sola fotografía cultural con crédito; no se agregan cuatro imágenes ajenas para cumplir un número.
- `still-page`: la carga y el scroll permanecen estables. El movimiento se concentra en diálogos y respuesta de controles, respetando reducción de movimiento.
- `eyebrow`: el detector confunde la etiqueta funcional «Buscar vino» del formulario con un adorno sobre la entrada Chardonnay. No se elimina una etiqueta accesible para satisfacer esa heurística.

Se conservan como advertencias la cantidad de tamaños tipográficos (incluye precio, navegación y marca del pie) y la ausencia de video. No se afirma una aprobación sin excepciones del inspector. Las capturas y mediciones quedan localmente en `.taste-skill/before` y `.taste-skill/after`, excluidas de Git.

## Límites de la comprobación

No se ejecutaron cobros, correos, despacho real ni emisión tributaria: no están integrados. La vista móvil se verificó en Chrome con viewport de 390 px, no en un teléfono físico. La disponibilidad comercial y la revisión legal requieren datos del responsable de la tienda.
