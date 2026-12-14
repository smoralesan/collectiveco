# COLLECTIVE Developers

Sitio original importado desde el ZIP del usuario. No modificar el diseño, las fuentes, las imágenes ni el contenido salvo petición explícita.

Conservar la resolución original de las imágenes proporcionadas por el usuario: no reducirlas ni recomprimirlas. Los heroes deben cargar archivos separados por URL, no imágenes base64 incrustadas en el HTML.

## Run & Operate

- `npm start` o `pnpm start` desde la raíz inicia el servidor original de COLLECTIVE.
- El servicio administrado `artifacts/collective: web` inicia `node server.mjs` mediante el script `dev`.
- El sitio y sus fuentes editables están en `artifacts/collective/`. Se sirve únicamente `dist/`.
- La publicación utiliza `node artifacts/collective/server.mjs` para servir `dist/` y aplicar las redirecciones HTTP 301. No sustituirlo por un servidor estático sin soporte equivalente para redirecciones.
- Para regenerar intencionalmente tras editar fuentes: `pnpm --filter @workspace/collective run regenerate` (Python 3).
- Los formularios originales de proyectos son demostraciones locales: no envían ni guardan datos. Las nuevas páginas `/hablemos/` y `/tengo-un-lote/` usan `/contacto/enviar`; el envío real requiere Resend y un remitente verificado (`RESEND_API_KEY` y `CONTACT_FROM_EMAIL`). Sin configurar, devuelven un error explícito y nunca simulan éxito.
- Hablemos usa `MAPBOX_PUBLIC_TOKEN` exclusivamente como token público de navegador, servido mediante `/contacto/config`. Muestra marcadores de cada edificio y filtros por ciudad; los grupos se separan al acercar el mapa. Las ubicaciones de Bogotá se contrastaron con Google Maps y los desarrolladores; Bosque y Pinares usan las coordenadas aportadas por el usuario. No sustituirlas por centros de ciudad ni por negocios homónimos.

- `pnpm --filter @workspace/api-server run dev` — run the API server (port 5000)
- `pnpm run typecheck` — full typecheck across all packages
- `pnpm run build` — typecheck + build all packages
- `pnpm --filter @workspace/api-spec run codegen` — regenerate API hooks and Zod schemas from the OpenAPI spec
- `pnpm --filter @workspace/db run push` — push DB schema changes (dev only)
- Required env: `DATABASE_URL` — Postgres connection string

## Stack

- pnpm workspaces, Node.js 24, TypeScript 5.9
- API: Express 5
- DB: PostgreSQL + Drizzle ORM
- Validation: Zod (`zod/v4`), `drizzle-zod`
- API codegen: Orval (from OpenAPI spec)
- Build: esbuild (CJS bundle)

## Where things live

_Populate as you build — short repo map plus pointers to the source-of-truth file for DB schema, API contracts, theme files, etc._

## Architecture decisions

_Populate as you build — non-obvious choices a reader couldn't infer from the code (3-5 bullets)._

## Product
- Bosque está oculto temporalmente en todo el sitio a petición del usuario. Conservar sus fuentes e imágenes. La visibilidad se controla en `artifacts/collective/source/components/project-visibility.json`; no volver a publicarlo sin que el usuario lo solicite.

- Aliados indicados por el usuario para el home: Plan:b Arquitectos y Ahead Operadores. El usuario pidió retirar M+Group de esta sección.
- Equanime, Mutum y Movec se presentan como «orígenes» en fichas/hero, y en el bloque desplegable del pie de página como «Trayectoria y créditos» (EXPERIENCIA PROFESIONAL de Juan Felipe Rojas para Equanime, MUTUM S.A.S. y MOVEC S.A.S., y PROYECTOS COLLECTIVE para Collective Developers), con su Nota general correspondiente.
- Magnolio es residencial, no turístico. Esta clasificación fue confirmada por el usuario y debe mantenerse en contenido, filtros y SEO.
- Fechas de entrega confirmadas por el usuario: Tuliv el Polo en 2024, Magnolio en 2023 y Tuliv Quinta Paredes en 2025.
- Tuliv Histórico y Tuliv Castellana están en construcción, según lo confirmado por el usuario; no presentarlos como entregados.
- MAUA, SAVVY y Acento son **Vivienda**, sin “Turística”, según la corrección del usuario. Mantener esa clasificación en el contenido y el SEO.
- Bosque: áreas desde 23 m² y precios desde $315.000.000 para pago de contado, confirmados por el usuario.
- Amenities confirmados de Pinares: Coworking, Spa, Hi-Fi Room, Sauna, Turco y Skybar con jacuzzis panorámicos.

## User preferences

- El sitio debe estar disponible en celulares y computadores, sin bloqueo móvil temporal. El usuario pidió retirar el bloqueo.

- Las URLs públicas de los proyectos deben seguir el formato nombre-ciudad-tipo, sin tildes y con guiones; conservar las rutas anteriores con redirecciones permanentes.
- El carrusel del hero principal debe mostrar Pinares primero, Tuliv Histórico segundo y cambiar de proyecto automáticamente cada 10 segundos.

## Gotchas

_Populate as you build — sharp edges, "always run X before Y" rules._

## Pointers

- See the `pnpm-workspace` skill for workspace structure, TypeScript setup, and package details
