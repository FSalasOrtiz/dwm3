---
name: Viña Urbana
description: Carta de vinos boutique y gestión de pedidos
colors:
  paper: "#f3f3ef"
  ink: "#171b18"
  primary: "#283e31"
  focus: "#aa7057"
  surface: "#e7e9df"
  muted: "#4e554e"
typography:
  display:
    fontFamily: "Switzer, Arial, sans-serif"
    fontSize: "clamp(48px, 5.5vw, 84px)"
    fontWeight: 500
    lineHeight: 1.04
    letterSpacing: "-0.035em"
  body:
    fontFamily: "Switzer, Arial, sans-serif"
    fontSize: "17px"
    fontWeight: 400
    lineHeight: 1.55
rounded:
  default: "0px"
spacing:
  desktop-margin: "4%"
  mobile-margin: "20px"
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "#ffffff"
    rounded: "{rounded.default}"
    padding: "15px 24px"
---
# Diseño de Viña Urbana

La carta de vinos organiza la tienda: cada cepa tiene una entrada tipográfica clara y un precio visible. Se conserva el logo original y se amplía su lenguaje de tinta oscura, blanco y cobre. La dirección `page-is-the-object` de Taste Skill guía la carta del primer bloque; no se simulan fotografías ni etiquetas comerciales.

## Colors
- Papel: `#f3f3ef`; tinta: `#171b18`; acción verde: `#283e31`.
- Cobre del entorno de la marca: `#aa7057`, reservado al foco y pequeños estados.
- Superficie secundaria: `#e7e9df`; texto secundario: `#4e554e`.
- Switzer 400, 500 y 600 alojada localmente; cuerpo 17 px, 16 px en móvil.
- Títulos: tracking −0.035 em, interlineado 1.04–1.08; máximo 84 px.
- Márgenes simétricos de 4% en escritorio y 20 px en móvil.
- Botones planos de esquinas rectas, mínimo 44 px de alto. Sin sombras, degradados ni adornos de tarjetas.

## Layout
Catálogo de cuatro columnas en escritorio, tres en tamaños intermedios y dos en móvil. Las imágenes se alojan localmente. Las 38 etiquetas tienen fotografías comerciales locales con atribución por producto. El primer bloque contrapone una carta verde bosque a una composición de tres botellas. Una fotografía de contexto del paisaje chileno acompaña la sección cultural y se acredita explícitamente como ajena a la tienda. El diseño reduce el movimiento de la dirección sorteada por tratarse de una tienda que necesita lectura y controles estables.

## Components
Filtros y búsquedas instantáneos. Carrito en panel lateral; detalle, cuenta, checkout y confirmación en diálogos nativos con foco y Escape. Transición de entrada de 180 ms; se desactiva con reducción de movimiento. Formularios con etiquetas visibles y errores próximos a su acción. Navegación por teclado, enlace para saltar al contenido, regiones de estado y controles con nombre accesible.

## Cava ampliada
Dirección `page-is-the-object`, seed 682681264: la carta de Viña Urbana se amplía en una cava editorial de etiquetas fotografiadas. Se conserva Switzer y verde bosque; papel neutro #f4f5f3. Categorías por estilo, favoritos persistentes, filtros combinados y selector de maridaje constituyen las interacciones centrales. El hero presenta botellas reales; se prescinde de vídeo para concentrar la atención en las etiquetas y reducir descargas. Movimiento de entrada visible por defecto y desactivado con reducción de movimiento.

## Corrección de fotografía y textos
La portada presenta una sola botella completa y su nombre, sin montajes de botellas rotadas. Categorías y productos usan superficies blancas, object-fit contain y encuadres consistentes; las imágenes no se tiñen mediante blend modes. Se retira la franja superior y se reemplazan eslóganes por textos concretos de navegación, catálogo, maridaje y conservación.

## Pie de tienda
Pie inspirado en la referencia proporcionada: banda de información de despacho, cuatro columnas de contacto, ubicación/horarios, ayuda y estado de pagos, más formulario de novedades e información legal desplegable. Fondo verde carbón, contraste claro y misma tipografía de la tienda. Contacto, dirección y horarios ficticios autorizados por el usuario; correo .example y número de muestra sin enlaces a terceros. No se presentan proveedores de pago como habilitados.

## Logo suministrado por el usuario
Se utiliza `frontend/assets/img/vina-urbana-logo.png` en encabezado, pie y favicon. Imagen original completa, proporciones conservadas y sin filtros de color ni recortes; tamaños adaptados a móvil.

## Logo con transparencia
La versión `vina-urbana-logo-transparent.png` elimina el fondo blanco con canal alfa real. Conserva el original como fuente. Encabezado con colores de marca y logo completo; pie oscuro con presentación monocromática clara para contraste, sin superficie rectangular detrás.
