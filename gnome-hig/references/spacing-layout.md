# Spacing & layout

## Base unit

GNOME's grid is built on a **6px base unit**, with most spacing expressed as multiples of it:

```css
--spacing-xs: 6px;
--spacing-sm: 12px;
--spacing-md: 18px;
--spacing-lg: 24px;
--spacing-xl: 36px;
```

Common uses: `12px` padding inside a boxed-list row, `18px`–`24px` page/content margins, `6px` gap between tightly related elements (icon + label), `12px` between unrelated elements in the same row.

## Corner radii

- Window corners: `15px` (this is a system-level value on GNOME's compositor — not something you'd normally replicate for a web app's own `<body>`, but relevant if you're mimicking a full "windowed" look, e.g. in a marketing screenshot mockup)
- Cards / boxed lists / dialogs: `12px`
- Buttons, small controls, individual boxed-list rows when *not* grouped: `6px`

Don't mix radii sizes within one component family — pick one radius for "card-level" containers and one smaller one for controls, consistently.

## Content width

GNOME apps generally avoid full-bleed text content on wide windows. A `AdwClamp`-equivalent pattern: constrain readable content to a max-width (commonly ~600–700px for lists/forms, wider for content like image galleries) and center it, letting the window/background extend full width. In CSS:

```css
.content-clamp {
  max-width: 640px;
  margin-inline: auto;
  width: 100%;
  padding-inline: var(--spacing-lg);
}
```

## Adaptive breakpoints

GNOME's philosophy (via libadwaita's `AdwBreakpoint`/`AdwNavigationSplitView`) is that an app should work from phone width up to desktop **without a distinct "mobile site,"** by collapsing structure rather than swapping layouts wholesale. The HIG gives concrete numbers: the smallest desktop size every app must support is **1024×600px**; an app that also targets phone form factors should scale down to **360×294px**. Design from the most constrained size upward, not the reverse — a layout that starts wide and gets squeezed down tends to break, while one designed narrow-first generalizes up cleanly.

- **Sidebar + content** → below a breakpoint (commonly ~600–768px), sidebar becomes a full-screen navigable page instead of a permanent side panel, with a back button to return to it.
- **Header bar content** → title/actions that don't fit get moved into a menu (hamburger) rather than wrapping or shrinking illegibly.
- **View switcher tabs** → moves to a bar at the bottom of the window once it no longer fits in the header bar (not hidden — see `patterns-navigation.md`).
- **Utility panes / secondary sidebars** → overlay the main view instead of squeezing it when width runs out.

At the large end: don't let related controls drift apart or text lines run uncomfortably long — put content in a max-width container (a `content-clamp`, see above) rather than letting it stretch full-bleed on an ultrawide window.

You don't need to implement full adaptive behavior unless the user asks for it — but if you're building a sidebar layout, mention that GNOME's convention is collapse-to-full-screen rather than a squeezed-in permanent sidebar, and ask if they want that.

## Motion

- Duration: `150–250ms` for most UI transitions (page/view crossfades can go up to ~300ms).
- Easing: ease-out for things appearing/expanding, ease-in for things leaving/collapsing.
- Always wrap in a `prefers-reduced-motion` check:

```css
@media (prefers-reduced-motion: reduce) {
  * { animation-duration: 0.01ms !important; transition-duration: 0.01ms !important; }
}
```
