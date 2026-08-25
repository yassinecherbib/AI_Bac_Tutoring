# TuniBAC AI refactor baseline

Date: 2026-08-25  
Repository: `AI_Bac_Tutoring(local)`  
Base commit: `d824be6`  
Branch: `master`

## Workspace state

The workspace was already dirty before this refactor. Existing user changes and
untracked project files were preserved. The backend environment file was not
rewritten or inspected for secret values.

## Initial verification

- Backend bytecode compilation passed with `backend/.venv/Scripts/python.exe -m compileall -q app`.
- The initial focused backend suite had one pre-existing failure: an upstream
  tutor failure was exposed as `AI_RATE_LIMITED` instead of the stable
  `AI_TUTOR_UPSTREAM_ERROR` contract.
- Frontend commands could not initially run through the project scripts because
  the system PATH did not expose the bundled Node/npm runtime. A later local
  dependency restore enabled direct TypeScript and ESLint verification.

## Current verification targets

- Backend: full unittest discovery and bytecode compilation.
- Frontend: TypeScript build, targeted lint for changed files, and full lint
  inventory.
- Vite production bundling is attempted with the repository's restored local
  dependencies. If the sandbox blocks esbuild from reading the workspace, that
  environment limitation is reported separately from source failures.

## Refactor boundaries

- Official corrections remain server-owned for persisted submissions and
  regular chat.
- Structured practice answer keys remain intentionally browser-visible because
  the current practice flow performs immediate local feedback; this is a
  documented exception pending server-owned practice grading.
- RAG retrieval is scoped by year, session, exercise, and optional sub-question,
  with bounded caching.

## Cleanup notes

No package-manager lockfile or pnpm store is part of this refactor. Temporary
dependency artifacts created during verification are removed before handoff.
