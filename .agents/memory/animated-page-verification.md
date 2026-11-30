---
name: Verificación de páginas animadas
description: Las capturas tempranas pueden mostrar estados transitorios en páginas con animaciones de scroll.
---

Una captura inicial de una página con animaciones de scroll no basta para diagnosticar contenido ausente: comprobar también el documento después de estabilizar fuentes y layout.

**Why:** Al integrar una página con GSAP, una captura temprana de un enlace a un capítulo mostró un área vacía; una comprobación con el layout asentado confirmó que la escena se renderizaba correctamente.

**How to apply:** Distinguir estados transitorios de fallos reales antes de modificar el diseño. Revisar el destino del enlace, las dimensiones de la sección y la vista asentada; no repetir pruebas completas solo por una captura tomada durante la transición.
