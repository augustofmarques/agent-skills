# Container patterns

Source: developer.gnome.org/hig/patterns/containers/*. Boxed lists are covered in `components.md` already — this file covers the rest of the container family.

## Windows

**Primary windows** host the app's main functionality — what shows on launch. Always resizable. Independent of each other (closing one shouldn't close others). Default size should match content: big enough for documents/video to be usable without resizing; small and tight for apps with limited UI (don't leave large areas of blank space).

**Secondary windows** (About, Preferences, a document's Properties window) belong to a primary window — closing the primary closes them too. Usually modal to their parent. Don't stack secondary windows on top of each other. Keep them simpler and no bigger than their parent.

General: Ctrl+W closes a window; modal windows also close on Esc. If an app restores its last view/content on relaunch, restore window size too.

## Header bars — button styling (the detail most web recreations get wrong)

Beyond the basic layout in `components.md` (start/center/end alignment), the HIG has a specific rule: **buttons in a header bar should have no visible background/border by default** — this applies automatically to icon-only, icon+label, and split buttons. But **text-label-only buttons, suggested/destructive-action buttons, and linked-button groups do NOT get this automatic flattening** — so avoid those specific styles in a primary window's header bar, since mixing flat and non-flat buttons there looks inconsistent. (Action dialogs are exempt from this — a Save/Cancel pair with real button styling is fine there.)

To group related buttons (e.g. back/forward) without using the linked-button style: add a spacer/gap between the groups instead — visual grouping via spacing, not via a bordered pill.

Always leave some blank drag-able space in the header bar. Header bar controls should have tooltips.

## Popovers

A small overlay attached to a button, opened/closed by it. Rules of thumb:
- Keep it small — should never cover more than ~⅓ of the parent window — and low in complexity.
- Don't mix many different control types in one popover; group same-type controls together.
- No *Close*/*Done* button needed in most cases.
- Esc must close it.
- Give it a heading only if its content's purpose isn't otherwise obvious.

## Utility panes

A vertical panel alongside the main view, for content *relevant to* that view — a tool palette, document metadata, browser history, spell-check results. (Contrast with a sidebar, which is itself a primary navigation surface — see `patterns-navigation.md`.)
- Left side if the pane affects/feeds the main view; right side if it's subordinate/supplementary to it.
- Can be permanent or user-toggleable (F9 is the standard shortcut to toggle it).
- Unlike a sidebar, a utility pane does not intersect the header bar.
- At narrow widths it should overlay the main view rather than permanently squeeze it (a "flap" pattern) — same adaptive principle as sidebars.
- A popover is a lighter-weight alternative worth considering before reaching for a utility pane.

**Bottom panels (terminal/build output, IDE-style apps):** the HIG's utility-pane page only formally covers left/right vertical panes — it doesn't define a horizontal, bottom-of-window variant. In practice, GNOME's own IDE (Builder) does use exactly this for its terminal/build-output panel, so it's a real, established convention in the ecosystem — just not one written down in the general HIG (which isn't scoped to IDE-specific needs). When you need one (a terminal, a build log, a search-and-replace bar), treat it as a utility pane rotated 90° rather than inventing a different visual language: quiet/flat chrome, a subtle divider instead of a heavy border, user-toggleable (a header-bar button, not just a keyboard shortcut, since F9 already means "the vertical one" in a window that has both), and overlay rather than permanently steal height at narrow/short window sizes. Say so if you're extrapolating this way for a user, since it's convention-by-precedent rather than a documented rule.

**Chat/AI-assistant panel:** a good concrete example of a *right-side* vertical utility pane done by-the-book — conversation history plus a composer input, relevant to whatever's open in the main view without being primary navigation. Give it its own small toolbar rather than sharing the main header bar (same "doesn't intersect the header bar" rule as any utility pane), and since it's the canonical vertical utility pane in a window that may also have a horizontal bottom panel, it's the one that should own the standard F9 toggle — leave the bottom panel to its own header-bar button, per the note above.

## Grid views

A grid of images (document thumbnails, a background/wallpaper picker). Guidelines:
- Give every item a genuinely unique thumbnail where possible.
- Order by what's most useful — often most-recently-added first.
- Keep visual styling minimal so the content itself is the focus; only add cell outlines if item shapes/appearances are irregular enough to need it.
- Offer a list-view alternative when per-item metadata (dates, authorship) matters more than visual browsing.
- Give the grid a max-width so rows don't become uncomfortably long on wide windows.

## List & column views

The scalable alternative to a boxed list — use these instead of boxed lists once the collection is large or dynamic (boxed lists are for small, static lists). Column views add sortable column headers.
- Keep each row simple — one or two elements typically.
- Differentiate multiple text elements in a row by size/weight, not just position.
- Icons in these views should be symbolic (see `icons.md`).
- Give the view a min and max width for adaptive scaling.
- Column sort indicator: **down arrow = natural order** (alphabetical, smallest-first, earliest-date-first), **up arrow = reverse**. Clicking an unsorted header sorts it naturally (down arrow) first; clicking again reverses it (up arrow).

## Selection & edit modes

Two distinct ways to act on multiple items in a collection (grid, list, or sidebar) — pick one, they serve different situations:

**Selection mode** — for intensive content management on large collections (archiving emails, adding several photos to an album). Only worth adding if there are **3+ possible bulk actions**; fewer than that, a context menu per item is enough.
- Normal state: hover reveals a checkbox on each item; clicking it (or secondary-click, or long-press on touch) selects it.
- Once anything is selected: clicking an item anywhere toggles its selection; the header bar swaps to a Cancel button + a heading showing the selection count; an action bar at the bottom shows the available bulk actions.

**Edit mode** — for a distinct, occasional editing task on a collection where the *primary* interaction is something else (e.g. reordering a playlist, when the primary interaction is playback). Only use it when there are just 2–3 possible per-item actions, small enough to show inline/overlaid on each item. Triggered by a dedicated Edit button; a "Done" button exits it. If editing actually *is* the primary interaction, don't gate it behind a mode at all — show the controls by default.
