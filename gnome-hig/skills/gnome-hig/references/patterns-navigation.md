# Navigation patterns

Source: developer.gnome.org/hig/patterns/nav/*. Search is covered in `patterns-controls.md`. This file covers the structural navigation patterns and how to choose between them — a common mistake is reaching for a sidebar or tabs when a simpler view switcher would do, or vice versa.

## Choosing a navigation pattern

| Situation | Use |
|---|---|
| 3–5 fixed, equally-important views (Albums / Artists / Playlists) | **View switcher** |
| More views than a view switcher comfortably fits, or dynamic/growing list of destinations (a messaging app's contact list, frequent back-and-forth) | **Sidebar** |
| A mutable set of open content items — pages, documents, images — in an editor/browser-style app | **Tabs** |
| Moving into and back out of drill-down content (clicking an item to see detail, then returning) | **Browsing** (back button, header bar updates per view) |

Don't combine all of these at once in one window — pick the one(s) that actually fit the content structure. Sidebars in particular should be avoided for apps whose content is meant to be rich/immersive, since the sidebar becomes a distraction.

## View switchers

Segmented control for switching between a small, fixed set of views — 3 to 5 is the target; more than that, use a sidebar instead.
- Label with nouns, header capitalization (*Albums*, not *View Albums*). Keep labels similar length.
- Can show an activity indicator (e.g. new content available) on a tab.
- At narrow window widths, it moves to a bar at the bottom of the window rather than disappearing — see `AdwViewSwitcherBar`.
- If used for a preferences window, views should be independent — a control in one view shouldn't silently affect another view's controls, since that dependency won't be discovered.

## Tabs

For a *mutable* set of content items (browser tabs, open documents) — not a fixed set of views (that's a view switcher).
- Icon + label allowed, but only use both if actually necessary — label alone or icon alone is often enough.
- Front-load the most useful information in the label — it may get ellipsized.
- Tab bar can always be visible if tabs are core to the app, or only appear once there's more than one tab.
- Every tab needs a context menu: standard items are *Move to New Window* (if supported) and *Close* (always last). Don't reference "left"/"right" in tab context-menu items — breaks in RTL locales.
- Standard shortcuts: Ctrl+T new tab, Ctrl+W close tab, Ctrl+Page Up/Down switch tabs, Ctrl+Home/End first/last tab, Ctrl+Tab switch, Alt+1–9 jump to tab N.

## Sidebars

A vertical list of navigable locations — for more destinations than a view switcher fits, or for dynamic/growing destinations (conversation list in a messaging app), or where frequent switching back and forth is the normal usage pattern.
- Order by what's most useful — for dynamic content, usually most-recently-updated first.
- Header bar controls that affect the sidebar list go *above* the sidebar list, not in the main content header.
- Rows can have multiple text lines + an image, but don't let the most important info get crowded out.
- Avoid sidebars entirely for rich/immersive-content apps.

## Browsing (drill-down navigation)

The pattern for "click an item → see its detail → back button returns you." Applies within grids/lists of content, or across multiple settings/info views.
- Back button sits at the top-left in LTR locales — a fixed, recognizable position, don't move it.
- The header bar should update to reflect the current view (heading, controls, and swap between primary/secondary menu — see `patterns-controls.md`) as browsing moves between views.
- Support the standard navigation shortcuts (see `accessibility-keyboard.md`): Alt+←/→ back/forward, Alt+↑ up, Alt+Home to starting location.
