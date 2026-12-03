# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Static HTML/CSS/JavaScript in `dron/index.html`, with the question set mirrored in `dron/questions.json`. No build step, no server, deployable to GitHub Pages.

## Users

Candidates preparing for the Serbian civil aviation drone exam (potvrda za upravljanje bespilotnim vazduhoplovima), studying independently on a laptop or phone in short sessions. They need to test recall, understand why an answer is correct, and focus on weak areas without wading through the source PDF.

## Product Purpose

Turn the official 142-question exam document into a usable practice tool. Success means a candidate can start a session in seconds, answer questions in the same format as the official exam, read a clear explanation, and see which areas need another pass.

## Positioning

A faithful, local-first study instrument for the CAD drone question set: the official question wording and answer key, combined with explanations, topic filtering, exam simulation, and a browsable reference — not a generic quiz template and not a replacement for the official exam.

## Operating Context

Used in focused study sessions before the exam, often on a laptop at a desk or on a phone during spare time. The source document is in Serbian (Latin script) and uses a combination format: statements a–h followed by four combination answers. The official key marks the correct answer as option a, so answer positions must be shuffled in practice to prevent positional learning.

## Capabilities and Constraints

- 142 questions from the 2020 CAD document, including 22 combination questions.
- Practice mode with immediate feedback and explanations; exam mode with a debrief at the end.
- Randomised option order; combination statements stay lettered because the answers refer to them.
- Filtering by seven topic areas, searchable question database, local progress statistics, retry-wrong flow.
- 142 static question pages with canonical URLs, QAPage structured data, an HTML index, sitemap, and robots.txt for search discovery.
- Per-question discussion through GitHub Discussions (giscus), restricted to signed-in GitHub accounts; no anonymous comments and no in-app moderation queue.
- Interactive airspace map built from the CAD KMZ (11.10.2021): conditional zones, airports, 5 km and 1.5 km circles, and CTR layers, with a clear historical/informational warning.
- A compact rules wiki: CAD and emergency contacts, sub-250 g rules, categories and registration, basic flight limits, and the transition to the 2027 EU-aligned regime with geo-zones.
- A serverless local assistant over the question bank, wiki and contacts. It uses retrieval rather than a downloaded generative model, so it answers from approved content and stays fast and offline-friendly.
- A small optional canvas break game (“Leti između zona”) hidden behind a footer link and the typed sequence `dron`; it never affects quiz progress.
- Single-page app, no backend, no external account. Works when opened directly from disk.
- Content is in Serbian; the interface should remain in Serbian.
- Source material may contain wording or logic inconsistencies; preserve the official key and explain context.

## Brand Commitments

- Explicit disclaimer: the author is not affiliated with, endorsed by, or acting for the Direktorat civilnog vazduhoplovstva Republike Srbije (CAD).
- No official CAD logo, insignia, or implied endorsement.
- The tone is practical, calm, and specific to exam preparation, never salesy or gamified.

## Evidence on Hand

- `dron/questions.json`: 142 structured questions with references, options, correct index, combination statements, and explanations.
- `dron/index.html`: working single-page implementation.
- `dron/README.md`: source link, publishing instructions, and disclaimer.
- No real user accounts, analytics, testimonials, or completion certificates exist.

## Product Principles

1. Practice should feel like the exam, not like a different toy.
2. Every answer earns an explanation; a score without a reason is not learning.
3. Keep the official wording and key visible, including awkward parts, and flag ambiguity rather than silently rewriting it.
4. Respect the candidate's time: one clear next action on every screen, no forced account, no dead ends.
5. Be honest about provenance and currency; the source is a 2020 document and regulations can change.

## Accessibility & Inclusion

Target WCAG 2.2 AA: keyboard-operable quiz and navigation, visible focus, readable Serbian diacritics, no color-only answer states, reduced-motion support, and a light theme suitable for daytime study. The source's small answer text should not be reproduced at small sizes.
