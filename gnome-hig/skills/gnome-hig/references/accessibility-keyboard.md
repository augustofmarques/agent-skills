# Accessibility & keyboard

Source: developer.gnome.org/hig/guidelines/accessibility.html, .../keyboard.html, and reference/keyboard.html. Relevant for both a native app and a web app — most of this (accessible names, keyboard operability, focus order) maps directly to standard web accessibility practice.

## Accessibility — general

Good design and accessibility reinforce each other — most of the principles in `design-principles.md` (simplicity, reduced effort) already help. Two concrete, always-applicable rules:

- **Every interface element needs a short, descriptive accessible name** — the text a screen reader announces. Don't rely on a default/generic one where a more specific label would help (e.g. "Close dialog" beats "Close" if there could be ambiguity).
- **Test with**: high-contrast mode, large-text mode, keyboard-only navigation, a screen reader, and an on-screen keyboard. If any of these break the interface, that's a real accessibility gap, not an edge case.

## Pointer & touch

Source: developer.gnome.org/hig/guidelines/pointer-touch.html. Applies to any UI with click/tap targets, not just a native touch-enabled app.

- Make click/tap targets large enough to use comfortably across pointing devices and physical abilities — don't shrink a target just because the icon inside it is small.
- Design device-agnostic: never instruct someone to "right-click" or "move the mouse" in UI copy, and don't gate a function behind one specific device or button — every pointer action needs a keyboard equivalent too (see below).
- Avoid interactions that are physically demanding as the *only* way to do something: double-clicking, or chording (multiple simultaneous buttons/fingers).
- Esc cancels an in-progress pointer operation (a drag, a shape being drawn) — same convention as closing a transient container, below.
- Three- and four-finger gestures, and drags from the top/bottom screen edges, are reserved by the system — don't intercept them. Two-finger gestures and left/right edge drags are fair game.
- Don't make hover the only way to reveal an action or a piece of information — anything hover reveals needs a non-hover (tap, keyboard, focus) equivalent too.

## Keyboard — shortcut key conventions

- Reuse the standard GNOME shortcuts (table below) wherever your app has the matching function — consistency aids discoverability far more than a clever custom shortcut.
- Assign shortcuts to your most-used actions only — not everything.
- Custom shortcuts: prefer **Ctrl+letter**. Use **Shift+Ctrl+letter** for the action that reverses/extends another (Ctrl+Z undo → Shift+Ctrl+Z redo is the model). Make them mnemonic (Ctrl+E for an edit action). **Don't use Alt** for shortcuts (conflicts with access keys below); **never use Super** (reserved for the system).
- Avoid shortcuts that need an awkward two-hand reach — some users can only use one hand on the keyboard.

## Access keys (Alt+letter to activate a labeled control)

Every labeled control should have one where feasible. Choosing the letter:
1. First letter of the label, if available.
2. Otherwise the first letter of another word in the label.
3. Otherwise a memorable consonant associated with the label (e.g. "x" in "Extra Large", "p" in "Replace").
4. Only fall back to a vowel once no consonant works.

Avoid assigning access keys to thin letters (i, l) or descender letters (g, y) — the underline indicator is less legible on them. Remember access keys travel with translation, so a collision-free key in English may collide once translated.

## Keyboard navigation

Every action must be reachable by keyboard alone, not just pointer/touch. Tab moves focus forward through controls in sequence (Shift+Tab backward); Ctrl+Tab / Shift+Ctrl+Tab do the same when Tab itself is claimed by the control (e.g. inside a text entry). A control's label should immediately precede it in focus order, so the label's access key actually lands on the right control.

| Key | Function |
|---|---|
| Tab / Shift+Tab | Move focus to next / previous control |
| Ctrl+Tab / Shift+Ctrl+Tab | Same, when Tab has another meaning (e.g. in a text field) |
| Return | Activate the focused control/item |
| Space | Toggle the focused control's state |
| F10 | Open primary/secondary menu |
| Menu key / Shift+F10 | Open context menu for the focused location |
| Esc | Close the current transient container (menu, popover, dialog) |

## Standard keyboard shortcuts (reference)

Support these where your app has the matching function — this is the shared vocabulary GNOME apps have trained users to expect.

**Basic**: Ctrl+W close · Ctrl+Q quit · F1 help · F9 toggle utility pane · F10 open menu · Ctrl+? keyboard shortcuts dialog · Ctrl+, preferences

**Content & files**: Ctrl+N new · Ctrl+O open · Ctrl+S save · Shift+Ctrl+S save as · Ctrl+P print · Shift+Ctrl+P print preview · Ctrl+M send/share · Alt+Return properties

**Editing**: Ctrl+Z undo · Shift+Ctrl+Z redo · Ctrl+X/C/V cut/copy/paste · Shift+Ctrl+V paste special · Ctrl+U duplicate · Ctrl+A select all · Shift+Ctrl+A deselect all · Ctrl+F find · Ctrl+G / Shift+Ctrl+G find next/previous · Ctrl+H find & replace

**View**: Ctrl++ / Ctrl+- / Ctrl+0 zoom in/out/reset · Ctrl+R reload

**Formatting**: Ctrl+B bold · Ctrl+I italic · Ctrl+U underline *(note: Ctrl+U collides with "duplicate" above — GNOME's own reference lists both; pick whichever fits your app and don't assume both are free)*

**Bookmarking**: Ctrl+D add bookmark · Ctrl+Alt+D edit bookmarks

**Navigation**: Alt+← / Alt+→ back/forward · Alt+↑ up · Alt+Home starting location · Ctrl+L enter location/URI · Page Up/Down previous/next page · Ctrl+Home/End first/last page

**Never use these — reserved by the system**: Alt+Tab family (window switching), Alt+F4 (close window), Alt+F6/F7/F8 (window management), Ctrl+Alt+Tab, Alt+Space, Ctrl+Alt+Delete.

If you build a keyboard-shortcuts dialog, group shortcuts into labeled sections (roughly following traditional menu-bar categories, but use "General" instead of "File" for broadly-applicable shortcuts).
