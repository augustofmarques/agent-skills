# Writing Style

Source: developer.gnome.org/hig/guidelines/writing-style.html (and app-naming.html for the app-name section below). Apply this to every label, button, heading, empty-state message, dialog, and toast you write for a GNOME-styled interface — it's one of the most distinctive and most-often-skipped parts of the HIG.

## App naming (if the project needs a name, not just UI copy)

A good app name: one or two simple nouns, related to the app's domain (e.g. "Celluloid" for a video player), short (under 15 characters), easy to say, pairs well with a simple icon concept, uses header capitalization ("Icon Preview" not "Icon preview").

Avoid: trademarks/other project names, a "G" prefix, complicated names or acronyms, puns/inside jokes, non-standard punctuation or run-together words ("SuperWriter"), made-up words.

Process if you're brainstorming one: list domain-related words → thesaurus for alternatives → narrow ~20 candidates to ~5 → check none are already taken → pick based on uniqueness, how it sounds spoken aloud, and fit with the app's character.

## General style

- Short and to the point. Find the fewest words that fully convey the meaning — but don't cut so much that it becomes ambiguous. A clear three-word label beats a vague one-word label.
- Neutral tone. Avoid "you"/"my" where possible. If something must be framed as belonging to the user, prefer **"your"** over "my" (e.g. "Your Records", not "My Records").

## Terminology

Use words familiar to the app's actual users/domain, not raw system/implementation terms. E.g. a medical app says "chart," not "patient record," if that's what clinicians actually call it. For standard UI parts themselves (window, pointer, sidebar), use GNOME's own terms.

## Translation-friendliness

- Don't build a sentence out of pieces spread across multiple controls — it breaks when translated.
- Avoid Latin abbreviations ("i.e.", "e.g.") — they don't translate cleanly and are unclear to screen readers. Use "for example" instead.

## Capitalization — the two styles, and exactly when to use each

**Header capitalization** — for headings (header bar titles, tab titles, view titles) and for short control labels that don't form full sentences: button labels, switch labels, menu items, tooltips.

Rule: capitalize the first letter of —
- every word with 4+ letters,
- verbs of any length ("Be", "Are", "Is", "See", "Add"),
- nouns of any length,
- the first and last word,
- both halves of a hyphenated word ("Self-Test", "Post-Install").

Examples: *"Create a Document"*, *"Find and Replace"*, *"Document Cannot Be Found"*.

**Sentence capitalization** — for labels that form sentences or run on to other text: checkbox/radio/slider labels, text-entry and field labels, combobox labels, and explanatory/body text in dialogs or notifications.

Rule: capitalize only the first word and normal proper nouns. Example: *"The document cannot be found in this location."*

Quick test: is it a short, sentence-fragment-style label (button, tab, menu item)? → header capitalization. Is it a full sentence or a form field label? → sentence capitalization.

## Heading style

Headings are terse, not full sentences: omit auxiliary verbs ("have", "is") and articles ("a", "an", "the"). "Three Documents Updated," not "Three Documents Have Been Updated." Headings normally use header capitalization.

There's also an **informal heading style** (used for toasts and banners, see `patterns-feedback.md`): write it as a real sentence including auxiliary verbs/articles, use **sentence** capitalization instead, but keep it bold. E.g. *"File has changed on disk"*, *"App is potentially unsafe."*

## Ellipses (…)

Add `…` to a label only if the action requires further input/confirmation before it happens: *Save As…*, *Find…*, *Delete…*. Don't add it to labels that just open a window without requiring further input, like *Properties* or *Preferences*.

## Periods (.)

UI text generally doesn't end with a period — this includes headings and short descriptions. Only use periods to separate multiple sentences within a longer piece of text.
