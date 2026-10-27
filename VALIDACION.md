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

## Ampliación de la cava · 26 octubre 2026

- 21 pruebas de integración aprobadas: catálogo de 18 entradas, fotos locales, cuatro estilos, conservación de precio/stock al reiniciar y flujos transaccionales anteriores.
- Navegador Chrome con base temporal: búsqueda, filtro de blancos, carrito, cantidades, persistencia, checkout, seguimiento, registro/login, permisos y administración, cambio de precio, cancelación, móvil 390 px, Escape, favoritos persistentes, stock, selector de maridajes y ficha técnica. Fotografías decodificadas correctamente y sin errores JavaScript.
- Sintaxis JavaScript y `git diff --check` aprobados.
- Dirección `page-is-the-object`, seed 682681264. Se conserva la marca; composición de carta verde y botellas, catálogo fotográfico, guía y journal. Se descarta el set fotográfico urbano sorteado porque el objeto de compra es la botella.
- Primera revisión visual: se corrigieron filtros móviles demasiado estrechos, texto menor de 13 px y cuerpo de descripción de 14 px. Entradas CSS visibles por defecto y con reducción de movimiento.
- Criterio visual final: diseño 8/10, usabilidad 8/10, creatividad 7/10, contenido 7/10; ponderado 7,7/10 (autoevaluación, no certificación). Límites: tres vinos originales sin fotografía, varios datos técnicos por confirmar y material comercial de referencia aún sin autorización para publicación comercial.
- Se conservan más de cinco tamaños tipográficos porque catálogo, controles de compra, detalle y portada tienen funciones distintas. No hay vídeo: fotografía de producto y lectura estable son prioritarias en esta tienda.
- Procedencias individuales de las 15 fotos: `frontend/assets/wines/credits.json`, enlazadas en catálogo/ficha. Fotografía de paisaje: Matetic, Winniepix, CC BY 2.0. Precios e inventario iniciales demostrativos; no se borró ni reinició la base existente.
- Inspector final: 0 FAIL y 2 WARN a 1440, 768 y 390 px. Advertencias restantes: diversidad tipográfica y ausencia de vídeo, justificadas arriba. Capturas finales revisadas en `.taste-skill/after/`.

## Corrección solicitada de imágenes y copy

Se quitó la franja superior y se sustituyeron eslóganes por información concreta. Portada con una botella completa; categorías con foto separada del texto; catálogo con superficies blancas y proporciones estables, sin rotaciones, zoom de hover ni modos de mezcla. Revisión visual en escritorio, tablet y móvil. Comprobación en Chrome a 1440/768/390 px: 18 productos, fotografías decodificadas, object-fit contain, ninguna transformación ni desbordamiento; categorías, ficha y JavaScript sin errores. Se mantiene la dirección existente sin nuevos sorteos. Valoración interna tras la corrección: diseño 8, usabilidad 8, creatividad 7 y contenido 7 (7,7 ponderado); fotografías originales y datos comerciales pendientes según lo indicado antes.


## Catálogo completo de 38 vinos

Se sumaron 20 etiquetas distintas y se completaron las tres entradas sin fotografía con etiquetas identificadas. Todas tienen descripción, maridaje sugerido, precio y stock demostrativos, imagen local y procedencia. La migración de las tres entradas originales actualiza nombre y textos una sola vez, sin alterar identificador, precio, existencias ni las líneas de pedidos previos. El seed sigue siendo idempotente.

22 pruebas de integración aprobadas, incluida la comprobación de las 38 imágenes y la conservación de precios/stock al actualizar las entradas originales.

## Pie comercial
Se trasladó el formulario de novedades al pie conservando registro, consentimiento y baja. Enlaces de ayuda abren la información correspondiente; Buscar un vino enfoca la búsqueda. Los datos de contacto, dirección y horarios son ficticios por solicitud del usuario y están identificados como demostrativos.
