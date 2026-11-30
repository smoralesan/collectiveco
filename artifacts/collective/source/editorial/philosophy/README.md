# Filosofía independiente

Contenido y escenas importados del paquete de Filosofía proporcionado por el usuario.

- El generador editorial del sitio integra `__init__.py` y `sections.json` en `/filosofia/`; no se ejecuta el generador independiente del ZIP.
- El menú, el footer, los metadatos, las rutas públicas y el aviso móvil siguen siendo los componentes actuales compartidos.
- Las imágenes de proyectos conservan las versiones actuales del sitio. La fotografía interior incluida en esta carpeta pertenece exclusivamente a la escena de Filosofía y no reemplaza la portada de Tuliv Quinta Paredes.
- GSAP y ScrollTrigger se sirven localmente, con las atribuciones del paquete en `GSAP.txt`.
- El audio es sintetizado, opcional, dura ocho segundos y no usa el micrófono.

Para regenerar, usar el comando habitual: `pnpm --filter @workspace/collective run regenerate`.
