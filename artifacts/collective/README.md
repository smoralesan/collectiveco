# COLLECTIVE Developers — Replit

Versión del 29 de noviembre de 2026. Incluye la última versión del home y 22 páginas internas, listas para ejecutar. No requiere claves, base de datos ni paquetes npm externos.

## Importar y ejecutar

1. En https://replit.com/import selecciona ZIP y carga collective-replit.zip.
2. Importa el proyecto conservando esta carpeta como raíz (package.json, .replit y server.mjs deben quedar juntos).
3. Pulsa Run. El comando es `npm start` (equivale a `node server.mjs`).
4. Abre Preview. El servidor escucha en `0.0.0.0:5000` y respeta `PORT` si la plataforma lo define.

El sitio ya viene generado dentro de dist/. Para publicar desde Replit, la configuración del sitio ejecuta `node artifacts/collective/server.mjs` desde la raíz del workspace. El servidor publica únicamente `dist/` y aplica las redirecciones permanentes de las rutas anteriores. No usar publicación puramente estática sin un soporte equivalente para redirecciones HTTP 301.

## Editar y regenerar

- Home: `source/home-actual/plantilla.html`.
- Header y catálogo: `source/components/collective_header.py` y `navigation.json`.
- Ciudades y tipos: `navigation.json` y `project_metadata.py`.
- Footer, eras y redes: `source/components/collective_footer.py`, `footer.json`, `footer.css` y `footer.js`.
- Formulario compartido: `source/components/lead_form.py` y `lead-form.css`.
- Internas y fichas: `source/editorial/build-pages.py`.
- Filosofía: `source/editorial/content.json`.
- Legales: `source/editorial/legal-profile.json` y `legal-content.json`.
- Imágenes y fuente de proyectos: `source/home-actual/recursos/`.

Después de cambiar las fuentes ejecuta `pnpm --filter @workspace/collective run regenerate` (requiere Python 3); luego recarga Preview. Edita las fuentes, porque regenerar reemplaza los HTML y assets de dist/. El comando `build` también regenera el sitio y comprueba la sintaxis del servidor.

Para comprobar que el home conserva contenido, enlaces e imágenes sin JavaScript: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s artifacts/collective/tests -v` desde la raíz del workspace. Define `HOMEPAGE_TEST_URL` con la URL del servidor local para comprobar también la respuesta HTTP.

## URLs de proyectos

Las rutas públicas usan `/proyectos/nombre-ciudad-tipo/`, por ejemplo `/proyectos/magnolio-bogota-residencial/`. Se generan a partir del catálogo confirmado en `source/components/navigation.json`. Los identificadores internos del contenido se conservan para no romper referencias; `project_routes.py` resuelve sus rutas públicas.

Al regenerar se actualizan los enlaces del sitio, canonical, Open Graph, breadcrumbs, sitemap y `redirects.json`. Las rutas cortas anteriores y la antigua ruta de Patio responden con HTTP 301 directo al proyecto actual, conservando los parámetros de consulta.

## Contenido incluido

Las imágenes de proyecto se conservan con su resolución original y se solicitan como archivos separados por URL, también en el inicio. No se incrustan como base64 ni se recomprimen para cumplir un límite de tamaño del HTML. El iframe conserva su sandbox; solo se autoriza cargar imágenes del dominio que sirve el sitio.

Las tres imágenes complementarias de Pinares se guardan sin transformar en App Storage y se sirven por rutas públicas `/media/pinares-2.png`, `/media/pinares-3.png` y `/media/pinares-4.png`. El servidor solo permite estas imágenes registradas; no hay una ruta pública para subir archivos ni para acceder a otros objetos. No copiar estos PNG grandes al repositorio. Se requiere la configuración de App Storage proporcionada por Replit para servirlos en desarrollo y publicación.

La imagen exterior al atardecer de Tuliv Quinta Paredes se conserva como JPEG original de 5504 × 3072 en App Storage y se sirve en `/media/tuliv-quinta-paredes.jpg`, tanto en la página como en las miniaturas y las vistas previas al compartir. Las imágenes principales en App Storage se registran en `source/components/project-images.json`; sus archivos originales no deben añadirse al historial de Git. El catálogo admite la extensión original del archivo y utiliza PNG cuando no se especifica otra.

La galería de la interna de Bosque Wellness Club utiliza los cinco PNG originales almacenados en App Storage: piscina, bar, exterior, loft y habitación. Sus dimensiones y versiones se registran en el mismo catálogo de imágenes; las imágenes se muestran completas, sin recortes ni recomprimir los archivos. La portada de Bosque y los demás proyectos no cambian al actualizar esta galería.

- Cuatro slides: Bosque, Pinares, MAUA y SAVVY, en ese orden. Preventas primero.
- Bosque: Tenjo | Club residencial. Pinares: Pereira | Vivienda Turística. Ambos en PREVENTAS con hero de landing.
- Ocho fichas de trayectoria y sus créditos: Equanime¹, Mutum² y Movec³.
- Footer con EN VENTAS para Bosque/Pinares, superíndices históricos, cuatro eras en acordeón, LinkedIn, Instagram y Powered by. MMS Capital.
- Elevator pitch, Nuevas formas de habitar, filosofía, método, cinco dimensiones de experiencia, legado y páginas legales.
- DM Sans e Instrument Serif desde Google Fonts; fuente de nombres de proyectos e imágenes incluidas.
- URL anterior de Patio redirige a Pinares.

Los formularios mantienen la validación y confirmación local de demostración: no envían ni guardan datos. El canal comercial/CRM está pendiente de conexión. Los datos comerciales no confirmados siguen indicados como pendientes.

El home se publica como HTML normal: contenido, encabezados y enlaces están disponibles sin JavaScript. `envoltura.html` define el documento público y su CSP; `documento-interno.html` es un export antiguo del visor y no participa en la generación. JavaScript mejora el carrusel, los menús y los diálogos. El servidor solo publica dist/; las fuentes editables no quedan expuestas por HTTP. Este paquete no incluye credenciales, historial Git ni la configuración del proyecto de Sites.

Documentación de Replit:
- https://docs.replit.com/build/import-from-providers
- https://docs.replit.com/features/project-setup/configuration

Pinares: interna ampliada con operación hotelera, vista, jacuzzis, skybar y agua purificada. Su contenido editable está en `source/editorial/pinares.json`, el renderer en `pinares_content.py` y los estilos en `pinares.css`.

Últimos ajustes incluidos: Pinares muestra «Lofts desde 23m² hasta 120m²» y «Desde $322.000.000» en el hero de su interna; el home conserva el precio y todo el bloque de texto de cada slide enlaza a su proyecto.
