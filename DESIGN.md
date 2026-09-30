---
version: alpha
name: "TuniBAC Exam Console"
description: "A focused BAC Informatique workstation that places readable exam paper inside precise developer-tool chrome."
colors:
  carbon: "#101820"
  console: "#17232D"
  paper: "#F4F2EB"
  clear: "#FEFEFC"
  tutor: "#28B8A8"
  tutor-action: "#0B746B"
  tunisian: "#D94A4A"
  warning: "#C8892D"
  border: "#D8DEDC"
  canvas-dark: "#0D1319"
  text-dark: "#F2F4EF"
typography:
  display:
    fontFamily: "Archivo, Arial Narrow, sans-serif"
  sans:
    fontFamily: "Source Sans 3, Segoe UI, sans-serif"
  mono:
    fontFamily: "IBM Plex Mono, Cascadia Code, monospace"
rounded:
  DEFAULT: "0.375rem"
  sm: "0.25rem"
  md: "0.375rem"
  lg: "0.625rem"
  pill: "999px"
spacing:
  xs: "0.25rem"
  sm: "0.5rem"
  md: "1rem"
  lg: "1.5rem"
  xl: "2rem"
  section-gap: "4rem"
  page-max: "90rem"
components:
  button:
    minHeight: "2.75rem"
  panel:
    borderWidth: "1px"
  field:
    minHeight: "2.75rem"
  navigation:
    minHeight: "4rem"
---

# TuniBAC Exam Console Design System

## Overview

### Creative North Star

The interface should feel like a Tunisian BAC paper opened inside a disciplined programming workstation: calm enough for long revision sessions, precise enough for code, and specific enough that it cannot be mistaken for a generic AI dashboard.

### Product context and register

- **Audience and primary job:** Tunisian BAC Informatique students practising real questions, understanding errors, and deciding what to revise next.
- **Target market and evidence:** Tunisia, established by the product brief, French BAC content, Darija correction mode, and local question packs.
- **Locale and language policy:** French owns interface copy. Darija is a tutor-response mode, not a second UI locale.
- **Usage scene:** Mobile-first revision with a presentation-quality desktop workspace. Sessions range from quick question checks to complete exam practice.
- **Register:** Hybrid. `/` and authentication are brand-forward; exam, exercise, practice, analytics, and admin routes are task-forward product surfaces.
- **Memorable signature:** A small Tunisian-red cursor beside the TuniBAC wordmark, with paper-like rules around real BAC exam metadata.
- **Restraint:** Forms, navigation, filters, tables, and long reading surfaces stay quiet and familiar.
- **Anti-references:** Purple AI gradients, glassmorphism, emoji controls, hacker-green terminals, floating card grids, decorative metrics, and perpetual hover motion.
- **Token ownership/runtime mapping:** Model B. `frontend/src/index.css` owns runtime variables. This document mirrors exact durable values; shared components consume semantic variables only.

## Colors

Carbon and console define the dark workstation shell. Paper and clear surfaces keep exam content readable. Tutor teal (`#28B8A8`) marks focus and small accents; darker teal (`#0B746B`) is used for readable links and filled primary buttons. Quiet borders use `#D8DEDC`. Tunisian red is a small brand cursor and the destructive semantic color; it never becomes a page-wide wash. Warning amber remains distinct from danger. Dark mode remaps semantic surfaces without changing their hierarchy.

## Typography

Archivo carries short marketing and page headings. Source Sans 3 carries French prose, controls, validation, and explanations. IBM Plex Mono is reserved for code, years, points, question identifiers, and trace status. Body text defaults to 16px with generous line height; uppercase is limited to short technical labels.

## Layout

The shared container is bounded at 1200px; long reading content stays near 720px. The spacing rhythm is 4/8/12/16/24/32/48px. The existing top navigation wraps at narrow widths while retaining every action. Below 768px content stacks. Practice keeps the same navigation and question flow as other study routes. No shared shell hides document overflow.

## Elevation & Depth

Hierarchy comes from tonal surfaces, 1px borders, and inset separators. Static cards do not lift on hover. Shadows are reserved for dialogs, menus, and the mobile navigation sheet. Blur and translucent glass are forbidden.

## Shapes

Controls use 6px corners and panels 10px. Pills are only for statuses, filters, and compact segmented choices. Icons use a consistent 1.75px stroke and appear with text for important actions.

## Components

### Foundational visual states

Every enabled control defines default, hover, focus-visible, active, disabled, and busy states. Focus uses a two-layer tutor-teal ring. Loading occupies reserved geometry. Error and success always include text or iconography beyond color.

### Buttons and actions

Buttons combine emphasis (`solid`, `outline`, `ghost`) with intent (`brand`, `neutral`, `success`, `warning`, `danger`). One decision area has one solid primary action. Busy labels do not change button width. Danger is visually separated from safe actions.

### Navigation and data display

All routes use the same compact top navigation. It wraps on narrow screens and retains existing links and actions. Breadcrumbs represent hierarchy. Lists remain semantic and wrap essential content rather than truncating it.

### Forms and overlays

Fields have visible labels, owned validation, `noValidate`, and stable error regions. Native select popups are accepted as the canonical select variant for this version. Dialogs own focus, Escape, background isolation, and restoration. Toasts acknowledge success but never replace actionable inline errors.

### Iconography

Icons are central inline SVG symbols with 16/20/24px sizes. Emoji are not product controls. The wordmark uses a small red cursor block as the only persistent brand flourish.

### Motion

Routine feedback uses 140–220ms color or opacity transitions. Cards do not move on hover or load. Reduced motion removes transitions and leaves content immediately available.

### Content and data visualization

Copy uses direct French verbs: “Choisir un examen”, “Envoyer à Amir”, “Réessayer”, and “Effacer les filtres”. Analytics use text labels, counts, and proportional bars; color never carries category meaning alone.

## Do's and Don'ts

- **Do:** Use real BAC content, question identifiers, code, and correction stages as design material.
- **Do:** Keep question text and tutor explanations readable before adding atmosphere.
- **Don't:** recreate glass cards, purple gradients, emoji actions, or generic AI feature tiles.
- **Don't:** use terminal styling on ordinary paragraphs, forms, or navigation merely for decoration.
