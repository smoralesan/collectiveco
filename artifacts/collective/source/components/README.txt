SiteHeader y SiteFooter compartidos

navigation.json: opciones, orden y fichas del megamenú.
collective_header.py: genera el mismo marcado para home e internas.
header.css: diseño y adaptación a distintos anchos.
header.js: apertura, cierre, Escape, foco y clic fuera del menú.

El home incorpora CSS y JS durante la generación para conservar su iframe
sandbox y su CSP. Las internas cargan los mismos archivos desde assets/.
No se descargan ni se reconstruyen menús mediante peticiones en el navegador.

Para aplicar un cambio a todo el sitio, edita este componente y ejecuta:

    python3 source/home-actual/generar.py

En la entrega ZIP, la fuente equivalente está en fuentes/components/ y se
regenera con python3 fuentes/generar.py.

SiteFooter

footer.json: enlaces, cuatro eras, créditos y contenido legal.
collective_footer.py: genera una única estructura para todas las páginas.
footer.css y footer.js: estilos, acordeón, créditos y diálogos legales comunes.
Los IDs de las notas conservan los enlaces existentes de home e internas.
El home usa __SITE_HEADER__ y __SITE_FOOTER__ como puntos de inserción.

Ciudad y tipo: campos city y project_type en navigation.json.
project_metadata.py genera la línea Ciudad | Tipo para heroes, tarjetas
y megamenú desde esos mismos campos.

Móvil (hasta 760 px): Menú abre un diálogo de pantalla completa; Proyectos abre su lista y Menú principal permite volver. El cierre permanece visible, Escape devuelve el foco y el fondo queda inerte. mobile_priority en navigation.json ordena los proyectos solo en móvil; escritorio conserva el orden original.

Catálogo móvil: group define development o history; menu_status es la etiqueta breve. Trayectoria agrupa ocho proyectos en un details nativo. Las miniaturas -menu.jpg se incrustan en el home y se sirven optimizadas en internas; las imágenes completas se usan en los heroes. La apertura respeta prefers-reduced-motion.
