# Viña Urbana

## Plataforma y alcance
Web en español de Chile, con precios CLP. Continúa el proyecto HTML y FastAPI existente. La marca y los nombres, descripciones y precios de tres vinos proceden de `frontend/legacy/index.html`.

## Usuarios y tareas
Personas mayores de 18 años que exploran vinos, comparan precios, gestionan un carrito y registran un pedido. Pueden comprar como invitados o crear una cuenta. Administración puede editar precios y stock, revisar pedidos, confirmar pagos comprobados externamente, avanzar sus estados y exportarlos.

## Datos reales y de demostración
Se conserva el logo original. No existen fotografías de productos en el repositorio. Las existencias iniciales y los maridajes adicionales son datos de demostración, no un inventario comercial verificado. No se inventan bodegas, cosechas, volumen, sellos, reseñas, direcciones ni teléfonos comerciales.

## Decisiones pendientes
Proveedor y credenciales de pago; cobertura, precios y condiciones de despacho; fotografías y ficha comercial de cada vino; condiciones legales y de privacidad; correo transaccional y recuperación de contraseña. No se realizan cobros ni se envían correos en esta versión.

## Stack
HTML, CSS y JavaScript sin framework, FastAPI y SQLite. El backend original apuntaba a MongoDB pero no incluía productos ni pedidos. Se usa SQLite para entregar persistencia transaccional ejecutable sin servicios adicionales. Se conserva el backend original como referencia en `backend/legacy`.
