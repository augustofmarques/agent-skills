# Controls (beyond buttons)

Source: developer.gnome.org/hig/patterns/controls/*. Buttons (flat/suggested-action/destructive-action) are covered in `components.md` — this file covers the rest of the standard control set and, critically, **when to reach for which one**, since that decision matters more than any individual control's styling.

## Choosing the right control for a value

| You need... | Use |
|---|---|
| A single on/off toggle with immediate effect | **Switch** |
| One or more independent choices in a list/form (not necessarily immediate) | **Checkbox** |
| Exactly one choice from a small visible set (2–~5) | **Radio buttons** |
| Exactly one choice from a larger set, not all visible at once | **Drop-down list** |
| A continuous numeric range (volume, brightness) | **Slider** |
| A precise discrete number, typed or nudged | **Spin button** |

### Switches
Preferred over checkboxes for binary settings — bigger click target, more "action-oriented." Only use a switch if the label alone makes both states obvious (e.g. "Automatic Location" is fine; if the on/off meaning isn't self-evident from one label, use radio buttons instead so both states can be labeled explicitly). Label with a noun, header capitalization. If a feature is unavailable, make the switch insensitive/disabled rather than lying about its state.

### Checkboxes
Sentence capitalization (form-field-style labels, not header-style — see `writing-style.md`). Independent multi-select; can also represent a property across multiple selected items, in which case show the **mixed** state rather than arbitrarily picking checked or unchecked. Word the label so both the checked and unchecked meaning are clear without reading a negative — *"Play alert sound"*, never *"Disable alert sound"*. If checking a box changes whether other controls are enabled, place it immediately above the controls it affects, so the dependency reads visually.

### Radio buttons
Sentence capitalization, same reasoning as checkboxes. Mutually exclusive choice from a small, fully-visible set — once the set is too long to show all at once (roughly 5+), use a drop-down instead. Specifically better than a switch when the on/off meaning isn't self-evident from one label, since each state gets its own explicit label. Exactly one option selected at all times, except when the group represents a property across multiple items with mixed values — show the group unselected/mixed rather than defaulting to one.

### Drop-downs
Use once a mutually-exclusive option set is too long for radio buttons to show comfortably, or space is tight — but only if the collapsed control's visible item plus its label still make the available choice obvious. Sentence capitalization for both the label and the items inside. Give the label an access key, and make sure every item's access key is unique within the enclosing window/dialog, not just within the drop-down itself.

### Sliders
For a fixed, ordered range where the *relative* adjustment matters more than typing an exact number — volume, brightness, playback position. Always show live feedback as it moves (the value, or its effect — a live preview, a level meter), not just on release. Mark significant points along the track with a tick or label where relevant (e.g. left/center/right on a balance control). An unbounded range is a sign to use a spin button instead. Pair with a spin button or text field showing the exact value when precision occasionally matters too, rather than forcing a choice between the two controls.

### Spin buttons
For a bounded numeric value where the *exact number* itself is meaningful — not just "more/less" (that's a slider). Right-justify the number so a column of spin buttons stays comparable at a glance. Sentence capitalization with an access key on the label. Pair with a slider only when both coarse and fine control genuinely help and live feedback is cheap to show — not by default.

## Menus

Menu button/item conventions:
- Label items with **verbs for commands**, **adjectives for settings** — header capitalization.
- 3–12 items per menu, 3–6 per submenu. **Don't nest submenus** — hard to navigate, especially by keyboard/touch.
- Group related items together; don't mix action items and checkbox/radio items in the same group.
- Order by importance/frequency — top and bottom positions get noticed most.

**Primary menu** (the app-wide "hamburger" menu): icon is `open-menu-symbolic`, lives at the end of the header bar (right, in LTR), accessibility label "Main Menu." Standard end-of-menu group: *Preferences*, *Keyboard Shortcuts*, *Help*, *About [App Name]*. Never put *Close*/*Quit* in it — that's what the window's own close button is for.

**Secondary menu**: scoped to the current view/content item (a document, a contact), not the whole app. Optional — only add one if there's actually enough to justify it. Don't duplicate primary-menu items like *Preferences*/*About*.

## Search

Use whenever there are more textual content items than fit comfortably in view (documents, a long list, a country picker) — but never make it the *only* way to find something.

- Standard pattern: a search bar that slides down from under the header bar, hidden until activated — by typing directly ("type to search"), Ctrl+F, or a toggling search button in the header bar.
- Make it **live**: update results as the user types, don't wait for Enter.
- Show "No results" (or similar) explicitly on an empty result set — see `patterns-feedback.md` for the empty-state pattern.
- Prefer incremental result display over waiting for the full result set.
- Search globally (all views), not just the current view — more predictable for the user.
- Be tolerant of typos/approximate matches where feasible; order by relevance.

## Command palette (not a documented HIG pattern — extrapolated)

The GNOME HIG has no page for this specific concept — there's no `AdwCommandPalette` or equivalent. If asked to build one (a `Ctrl+K`/`Ctrl+Shift+P`-style overlay that searches *actions*, not content), the closest legitimate combination is: the **search** pattern above (overlay, live filtering as you type, explicit "no results" state, tolerant of typos) for the input and filtering behavior, a **boxed list** (`components.md`) for the result rows, and the **popover** rules (`patterns-containers.md`: Esc closes, keep it low-complexity, optional heading) for how contained/dismissible it should feel — though a scrollable list of many commands outgrows a popover's own size/complexity limits in practice, so the result ends up closer to a small dialog. Say so explicitly when you build one — it's a combination of documented patterns, not a documented pattern itself.

One concrete trap: don't default to `Ctrl+Shift+P` for it just because that's the VS Code convention — that combination is already reserved in GNOME's standard shortcuts for **print preview** (see `accessibility-keyboard.md`). `Ctrl+K` is a safer pick: it isn't claimed by anything in GNOME's standard-shortcuts table, and it's itself a widely recognized quick-open/search convention in other apps.

## Overlaid controls

Semi-transparent controls floating on top of content instead of a permanent, opaque toolbar — libadwaita's `.osd` style class (native: `GtkOverlay`). Use to cut visual clutter when the controls aren't the focus most of the time — the standard example is video playback controls. Don't use it where seeing the control's effect on the content directly matters (e.g. an image editor's toolbar) — an overlay covering the very thing it edits works against the task. Show on pointer movement over the content, or on tap for touch; anchor to an edge or float, following whatever convention already exists for that context (side arrows for an image viewer, a bottom bar for video).
