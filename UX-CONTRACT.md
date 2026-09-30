# UX Contract

## Product context

- Audience: Tunisian BAC Informatique students; administrators maintain exam content.
- Primary jobs: browse exams, answer questions, receive structured correction, ask follow-ups, and review concept gaps.
- Target market: Tunisia.
- Active locale: `fr`; Darija (`DZ`) applies to tutor responses only.
- Timezone/calendar policy: no date-sensitive product workflow in the current frontend.
- Accessibility target: WCAG 2.2 AA.

## Business-context sources

| Domain / scope | Authoritative source | Source type | Reviewed date |
|---|---|---|---|
| Permission model | `docs/SECURITY.md` | Permission policy | 2026-08-22 |
| API and data behavior | `docs/API.md` | API contract | 2026-08-22 |
| AI and persistence boundary | `docs/ARCHITECTURE.md` | Architecture contract | 2026-08-22 |
| Hard deletion | `backend/app/routers/exams.py`, `backend/app/routers/exercises.py` | Domain implementation | 2026-08-22 |
| Billing / payment | Not applicable | — | 2026-08-22 |
| Legal copy | No maintained legal brief | Known boundary | 2026-08-22 |

## Visual contract

- Project design source: `DESIGN.md`.
- Token ownership: existing runtime canonical (Model B).
- Runtime source: `frontend/src/index.css` semantic variables.
- Supported themes: light and dark through the existing saved toggle.
- Drift gate: DESIGN lint, premium audit, raw-color and legacy-class searches, browser comparison.

## Canonical UI Map

| Capability | Canonical owner | Source of truth | Allowed variants | Verification |
|---|---|---|---|---|
| Select/Listbox | Shared `SelectField` wrapping native select | DESIGN + this contract | native | keyboard + browser popup |
| Form | React Hook Form + Zod or shared field adapter | this contract | auth / admin | validation tests |
| Scrollbar | Global application stylesheet | DESIGN | stable-gutter exception | computed style |
| Toast | Shared `ToastProvider` | this contract | success / info / error | live-region test |
| CRUD | Existing typed API modules | API contract + this contract | return / stay | full-flow browser test |

## Component behavior

| Component | Default | Hover | Focus | Active | Disabled | Busy | Error |
|---|---|---|---|---|---|---|---|
| Button | stable label | tonal border change | visible ring | slight inset | inert + explained | stable spinner | inline/persistent |
| Icon button | accessible name | tonal surface | visible ring | pressed | inert | stable | adjacent text |
| Input | labeled | border change | ring | n/a | inert | adornment slot | inline associated text |
| Secret input | masked | border change | ring | toggle pressed | inert | n/a | inline associated text |
| Textarea | resize none | border change | ring | n/a | inert | counter stable | inline associated text |
| Table/list | semantic rows | tonal row | link/button ring | current state | n/a | stable loader | retry panel |

## Dataset navigation

- Exam catalog: render all; domain is bounded to BAC years and filters are server-backed.
- Concept gaps: render all returned concepts.
- Admin table: preserve current API-backed complete list; backend pagination is out of this redesign.
- URL state: exam year/session/section and concept-gap category are URL-owned.
- Empty, no-results, error, and loading are distinct stable states.
- No table selection or bulk operation exists.

## Flow ledger

| Operation | Trigger | Pending | Success destination | Success feedback | Failure recovery | Focus outcome | Source ref |
|---|---|---|---|---|---|---|---|
| Login/register | Named submit action | stable busy button | validated `returnTo` or `/exams` | route change | form banner + inline errors | destination heading | `docs/API.md` |
| Submit answer | “Envoyer à Amir” | stable tutor status | stay in exercise | correction trace appears | preserve answer + retry | correction heading | `docs/API.md` |
| Send chat | “Envoyer” | message pending | stay in composer | assistant reply | retain failed message + retry | composer | `docs/API.md` |
| Filter exams | select value | stable list loader | same route/query | result count | retry/clear | filter or results heading | `docs/API.md` |
| Create admin record | “Créer…” | stable busy button | stay in admin list | toast | preserve form + inline error | new row/list heading | `docs/API.md` |
| Hard-delete exam | “Supprimer définitivement” | dialog action busy | admin list | toast | keep dialog open + retry | next row/list heading | backend exam router |
| Cancel/back | “Retour…” | none | owning route | none | unsaved warning where applicable | originating context | route hierarchy |

## Navigation and responsive behavior

- Titles follow `{Page} — TuniBAC AI`; loading, not-found, and forbidden states own honest titles.
- All routes use the existing top navigation. It wraps at narrow widths without hiding available actions; practice keeps the same navigation.
- Breadcrumbs show real exam hierarchy. Browser Back preserves URL-owned filters.
- 403 explains the Admin role boundary; 404 does not imply permission failure.
- Sticky UI uses scroll padding and never obscures focused content.

## Overlays and feedback

- Dialogs are app-owned, modal, Escape-dismissible where safe, and restore focus.
- Hard delete names the object and states that recovery is impossible. No Undo is offered because the API has no restore endpoint.
- Toasts appear bottom-right on desktop and above mobile navigation, deduplicate, and use polite live regions.
- Layer order: base 0, sticky 100, dropdown 200, tooltip 300, header 400, backdrop 500, dialog 600, sheet 700, toast 900.

## Async and resilience

- Queries may retry safe reads once; mutations never retry automatically.
- Duplicate submissions and chat sends are blocked while pending.
- Student answers remain in component state after failures; no new persistent draft storage is introduced.
- `503` AI failures show safe message, retryability, and request ID.
- Practice follow-ups remain browser-held; regular chat remains persisted by the backend.
- No simulated token streaming is shown for non-streaming endpoints.

## Validation

- Authentication uses React Hook Form + Zod. Other repeated fields use shared adapters.
- Product forms declare `noValidate`; invalid submit focuses the first error.
- Passwords are masked with a show/hide control and correct autocomplete values.
- Textareas use `resize: none` with adequate height or auto-grow.

## Permission and clipboard

- Admin navigation is hidden for students; direct `/admin` navigation returns a 403 surface.
- Server authorization remains authoritative.
- No secret-copy UI exists in the current scope.

## Migration status

- Migration ledger: current implementation plan/task.
- Canonical owners: semantic variables and shared UI/layout components under `frontend/src/components`.
- Rollback: route-sized slices; legacy classes remain until their final consumer is migrated.
- Removal gate: build, browser state matrix, strict audit, and zero legacy references.

## Verification

- Required: lint, TypeScript/Vite build, DESIGN lint, strict premium audit, anti-pattern search.
- Browser matrix: 390×844, 768×1024, 1440×900; light/dark; keyboard; reduced motion.
- Canonical sibling comparison: exercise and practice answer/correction workflows.
- Failure paths: exam fetch, answer submission, chat retry, auth rejection, analytics fetch, hard delete.
