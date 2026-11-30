# COLLECTIVE Developers

Sitio original importado desde el ZIP del usuario. No modificar el diseño, las fuentes, las imágenes ni el contenido salvo petición explícita.

## Run & Operate

- `npm start` o `pnpm start` desde la raíz inicia el servidor original de COLLECTIVE.
- El servicio administrado `artifacts/collective: web` inicia `node server.mjs` mediante el script `dev`.
- El sitio y sus fuentes editables están en `artifacts/collective/`. Se sirve únicamente `dist/`.
- La publicación estática utiliza directamente el `dist/` original, sin regenerar ni transformar los HTML.
- Para regenerar intencionalmente tras editar fuentes: `pnpm --filter @workspace/collective run regenerate` (Python 3).
- Los formularios originales son demostraciones locales: no envían ni guardan datos.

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

_Describe the high-level user-facing capabilities of this app once they exist._

## User preferences

_Populate as you build — explicit user instructions worth remembering across sessions._

## Gotchas

_Populate as you build — sharp edges, "always run X before Y" rules._

## Pointers

- See the `pnpm-workspace` skill for workspace structure, TypeScript setup, and package details
