# Rejon — design system

## Idea

A daylight aeronautical briefing sheet. The page should feel like a chart folder and a flight-plan strip, not a dark dashboard or a rounded SaaS quiz. Structural lines, chart zones, clearance-strip rows, and rubber-stamp results carry the identity.

## Palette

| Token | Value | Job |
| --- | --- | --- |
| `--paper` | `#F2F5F9` | Page ground; cool blue chart paper |
| `--white` | `#FBFCFE` | Briefing panels and option rows |
| `--ink` | `#132A3D` | Primary text and structural rules |
| `--muted` | `#4B6277` | Secondary text; AA on paper and blue-soft |
| `--blue-deep` | `#123F63` | Primary action, progress, clear/proceed |
| `--blue-soft` | `#DCE9F4` | Soft blue wash for badges and info |
| `--orange` | `#B94A27` | Restriction, error, wrong answer |
| `--orange-deep` | `#A94225` | Orange text on soft orange |
| `--amber` / `--amber-soft` | `#E9B949` / `#FBF0CF` | NOTAM-style notice |
| `--success` | `#0A6AA8` | Correct answer |
| `--success-soft` | `#D9EAF6` | Correct answer wash |

## Type

- Display and data: **Barlow Condensed** 500/600/700, self-hosted from `assets/fonts/`.
- Reading text: **Atkinson Hyperlegible** 400/700, self-hosted from `assets/fonts/`.
- H1 uses a fluid clamp up to 6.1rem; body 17px; UI labels 12px minimum; no monospace styling for labels.
- Serbian diacritics are covered by the `latin-ext` files.

## Layout

- 1180px content frame; 78px chart-folder header.
- Home: asymmetric 12-column hero, copy left and authored SVG airspace chart right; a single flight-plan strip below for mode, count, area, and start.
- Quiz: 980px briefing sheet; route-progress line with a small drone marker; question panel with lettered statement table and clearance-strip answers.
- Result: score as a large condensed numeral and stamped debrief, ruled fact table, category bars, expandable review log.
- Browse: AIP-style index of ruled rows, not cards.
- Mobile: chart stacks under the hero; plan becomes one column; header navigation stays available.

## Components

- **Primary button:** flat `--blue-deep`, 2px radius, sentence case.
- **Secondary:** 1px ink or line-strong outline, transparent fill.
- **Option row:** 1px rule, 25px letter square, hover shifts 2px right; selected gets an ink outline; correct/wrong get blue/orange wash and a rotated dashed stamp.
- **Statements:** ruled table with lowercase letter squares.
- **Notice:** dashed amber slip, no colored left border.
- **Inputs:** flat 1px rule, 2px radius, blue focus ring.

## Break game

A deliberately small canvas break: paper chart grid, pale restricted-zone columns, a drawn quadcopter, one-button lift, local high score. It lives in a quiet modal and is discoverable from the footer or by typing `dron` on the home screen.

## Local assistant

The assistant is a working tool, not a chat toy: a compact transcript rail, source links under each answer, suggested prompts, and a clear “radi lokalno” status. It uses the same flat paper surfaces and avoids pretending to be a general chatbot.

## Wiki

The rules page reads like a marked-up briefing folder: a sticky contents rail, ruled sections, compact data tables, contact blocks, and a four-number emergency strip. It keeps legal caveats visible and links every claim back to an official source.

## Map

The airspace map is a chart layer, not a dashboard: Leaflet with a muted OpenStreetMap base, flat zone fills, dashed radius rings, a compact layer rail, and a text index of every feature. The map is explicitly a snapshot of the 2021 KMZ, never a live navigation source.

## Static question pages

Every question also exists as a static sheet: breadcrumb, question, marked options, explanation, reference, previous/next, similar questions, and a GitHub-only discussion block. The discussion is loaded on demand and never pretends to be an anonymous comment box.

## Motion

One page-load moment: the dashed route draws across the airspace chart and the drone marker fades in. All other motion is state feedback: option hover, selection, check stamp. `prefers-reduced-motion` removes it.

## Accessibility

WCAG 2.2 AA target; Lighthouse accessibility 100 on the built page. Keyboard 1–4/5 (depending on the number of options) and Enter, visible focus, status live region, colour never the only signal (text stamps and "tačno" labels), no text below 11px, no dark-only surfaces.
