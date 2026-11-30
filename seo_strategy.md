# SEO Strategy

## In scope
- COLLECTIVE Developers Spanish-language public real-estate marketing site: home, project catalog and detail pages, philosophy, method, experience, legacy, and legal pages.
- Served static HTML in `artifacts/collective/dist/` and its editable generators/templates under `artifacts/collective/source/`.

## Out of scope
- Unserved React starter files, design sandbox, API scaffolding, authenticated/internal tooling.

## Target audience
- Spanish-speaking prospective property buyers and real-estate investors in Colombia; brand and development partners.

## Primary topics
- COLLECTIVE Developers, residential developments, Bosque Tenjo, Pinares Pereira, tourism housing, architecture and living experiences.

## Rendering and crawler assumptions
- Node static server publishes only dist; no automatic HTML regeneration on build. Internal pages are pre-generated HTML; homepage uses a JavaScript-populated srcdoc iframe.
- Public pages should be indexable, shareable, and available to search/AI retrieval crawlers. No preferred canonical hostname is established in source.

## Constraints and dismissed categories
- Preserve original design, fonts, images, and content unless explicitly asked to change them; scan recommends changes only and does not edit site files.
- Lead forms are documented local demonstrations; CRM delivery is not an SEO defect.
- No explicitly dismissed issue categories.
