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
Catálogo de tres columnas en escritorio y una en móvil. Las imágenes se alojan localmente. La fotografía de las etiquetas es un pendiente explícito. El primer bloque usa el logo y una carta tipográfica. Una fotografía de contexto del paisaje chileno acompaña la sección cultural y se acredita explícitamente como ajena a la tienda. El diseño reduce el movimiento de la dirección sorteada por tratarse de una tienda que necesita lectura y controles estables.

## Components
Filtros y búsquedas instantáneos. Carrito en panel lateral; detalle, cuenta, checkout y confirmación en diálogos nativos con foco y Escape. Transición de entrada de 180 ms; se desactiva con reducción de movimiento. Formularios con etiquetas visibles y errores próximos a su acción. Navegación por teclado, enlace para saltar al contenido, regiones de estado y controles con nombre accesible.
