---
name: gnome-hig
description: Apply GNOME Human Interface Guidelines (GNOME HIG / libadwaita design language) to web apps, mockups, or native GTK4/libadwaita UI. Use this whenever the user asks for a "GNOME-style", "libadwaita", "Adwaita", "GTK-looking", or "Linux desktop native" interface, wants to review/refine existing UI against the GNOME HIG, or asks about GNOME/GTK-specific icon choice, keyboard shortcut conventions, or UI copy/capitalization — even when they don't say "GNOME" explicitly (e.g. "what shortcut should undo use in my GTK app", "write the empty-state text for my Adwaita app", "should this be a switch or a checkbox"). Covers color tokens, typography, spacing/layout, component patterns (header bars, boxed lists, sidebars, view switchers, toasts, switches, buttons), icon usage, accessibility/keyboard conventions, and GNOME's writing-style rules. Always check this skill before generating GNOME/Adwaita-styled markup, CSS, copy, icons, or shortcuts, even for a single component.
---

# GNOME HIG

Helps implement the GNOME Human Interface Guidelines — the design language behind GNOME apps (Files, Settings, Text Editor, etc.) and the libadwaita widget library. Primary target here is **web** (HTML/CSS/React), since that's the current use case, but the same tokens apply to a native GTK4/libadwaita app; note the differences where relevant (see `references/components.md`).

## How to use this skill

This is a toolbox, not a template to dump wholesale. Read `references/*.md` for the specific piece the user wants (color, type, spacing, a specific component), and implement only that — the rest of the UI stays as it was, unless the user explicitly asks for the full treatment. When in doubt about scope, ask which pieces they want rather than assuming "all of it."

Modules:

- `references/design-principles.md` — the underlying philosophy (design for people, make it simple, reduce effort, be considerate) plus the "how much custom styling is appropriate" restraint rule. Read this when a decision isn't about a token/component but about "should this even work this way" (or "should I even be styling this at all").
- `references/writing-style.md` — capitalization rules (header vs. sentence), ellipsis usage, tone, heading style, and app-naming guidance. Apply the capitalization/tone rules to every label/heading/button text you write, not just when explicitly asked to "write copy."
- `references/color.md` — libadwaita named color tokens (accent, destructive, success, warning, window/view/card/sidebar backgrounds), light + dark values, how to wire them as CSS custom properties.
- `references/typography.md` — font stack (Adwaita Sans / Cantarell fallback), type scale, weight usage, style don'ts (no italics, no all-caps, no hard-coded sizes), and correct Unicode punctuation.
- `references/spacing-layout.md` — spacing unit, common margins, corner radii, adaptive breakpoints with the HIG's actual minimum sizes (1024×600 desktop, 360×294 phone).
- `references/components.md` — header bar (basic layout), boxed lists, sidebar nav, view switcher, toasts, switches, buttons (flat / suggested-action / destructive-action), how each translates from native GTK to HTML/CSS.
- `references/patterns-containers.md` — windows, header bar button-styling rules, popovers, utility panes (including bottom/terminal-style panels, a real but HIG-undocumented convention), grid views, list & column views, selection/edit modes.
- `references/patterns-navigation.md` — choosing between view switcher / sidebar / tabs / browsing, plus the specific rules and shortcuts for each.
- `references/patterns-feedback.md` — decision guide for toast vs. banner vs. dialog vs. notification vs. empty-state placeholder, plus specific rules for each (e.g. prefer undo over confirmation dialogs).
- `references/patterns-controls.md` — switch vs. checkbox vs. radio vs. drop-down vs. slider vs. spin button (when to use which, plus each one's own labeling/layout micro-rules), menu structure/labeling rules, the search pattern, overlaid (floating/OSD) controls, and a command-palette recipe (explicitly extrapolated — not a documented HIG pattern — with a shortcut-collision warning for `Ctrl+Shift+P`).
- `references/icons.md` — symbolic vs full-color icon styles, sizing rules, and — per the HIG — when an icon should actually be used at all vs. paired with or replaced by a text label. Consult this any time icons come up, not just when asked for "icon design."
- `references/accessibility-keyboard.md` — accessible-name basics, pointer/touch guidance (target sizing, gesture restrictions, device-agnostic design), access-key (Alt+letter) conventions, keyboard-navigation requirements, and the full standard-shortcuts reference table (Ctrl+S save, Ctrl+Z undo, etc.) — check before assigning any shortcut, to reuse the existing convention instead of inventing one.

This is a complete pass through developer.gnome.org/hig's Guidelines and Patterns sections, including every individual control's micro-guidance, pointer/touch input, the UI-styling restraint principle, and content typography. If something still turns up missing or the HIG has since changed, ask and I'll re-check the live page.

## Core principles (keep these regardless of which piece you implement)

- **Flat, quiet chrome.** No heavy borders, drop shadows, or gradients as default state. Depth comes from subtle background-color steps (window → view → card), not shadows.
- **One accent, used sparingly.** Accent color marks the single primary/active thing per view (a suggested action, an active tab, a selected row) — not every button or link.
- **Boxed lists over bordered tables.** Grouped rows with dividers and rounded container corners are the default pattern for settings/list-style content, not raw `<table>` grids.
- **Adaptive by default.** GNOME apps are built to reflow to narrow widths without a separate "mobile" redesign — sidebars collapse, header bar content stacks. Don't hardcode desktop-only layouts if the user cares about this (ask if unclear).
- **Restrained motion.** Transitions exist to explain a state change (~150–250ms, ease-out), never to entertain. Always respect `prefers-reduced-motion`.

## When implementing for web specifically

Ship the tokens as CSS custom properties (`:root` + `[data-theme="dark"]` or `prefers-color-scheme`), not hardcoded hex in components — that's how libadwaita itself works, and it's what lets the user pick which pieces to adopt without a big-bang rewrite. Font stack should fall back gracefully since Adwaita Sans/Cantarell aren't preinstalled outside GNOME (see `references/typography.md` for the exact fallback chain and where to self-host if needed).

Before writing code, confirm with the user (briefly, if not already obvious from the conversation): which pieces they want (tokens only? one component? full layout?), and whether dark mode support matters for this pass.
