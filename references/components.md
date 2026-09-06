# Components

For each: what it is natively (GTK4/libadwaita), and how to approximate it in HTML/CSS for a web app.

## Header bar

Native: `AdwHeaderBar` — flat top bar, window title centered or start-aligned, icon-only buttons at the edges, no visible container border by default (border only appears via `--headerbar-shade-color` when needed for contrast against content).

Web version:
```css
.header-bar {
  display: flex;
  align-items: center;
  height: 46px; /* GNOME's header bars are noticeably compact */
  padding-inline: var(--spacing-sm);
  background: var(--headerbar-bg-color);
  color: var(--headerbar-fg-color);
  border-bottom: 1px solid var(--headerbar-shade-color);
}
```
Buttons inside are flat/icon-only by default (see Buttons below) — a header bar full of bordered/filled buttons is the most common way to make something look "not GNOME." That flattening has real exceptions (text-label buttons, suggested/destructive-action, linked-button groups) — see `patterns-containers.md` for the full rule before styling header-bar buttons.

## Boxed lists (the single most GNOME-identifying pattern)

Native: `GtkListBox` with the `.boxed-list` style class — rows grouped in a rounded container, thin dividers between rows (not full borders), no per-row shadow.

Web version:
```css
.boxed-list {
  background: var(--card-bg-color);
  border-radius: 12px;
  overflow: hidden;
}
.boxed-list > .row {
  padding: var(--spacing-sm) var(--spacing-md);
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
}
.boxed-list > .row:not(:last-child) {
  border-bottom: 1px solid var(--card-shade-color);
}
.boxed-list > .row:hover {
  background: color-mix(in srgb, currentColor 5%, transparent);
}
```
Use this instead of a bordered `<table>` or individually-carded list items for any settings-style or list-of-things UI. Row content pattern: icon (optional) → title + dimmed subtitle stacked → trailing control (switch, chevron, button) pushed to the end with `margin-inline-start: auto`.

## Sidebar navigation

Native: `AdwNavigationSplitView` — sidebar and content are two panes with distinct background tones (`--sidebar-bg-color` vs `--view-bg-color`), no border between them (the color difference is the separator). Collapses to full-screen on narrow widths (see spacing-layout.md).

Web version: two-column flex/grid, sidebar gets `background: var(--sidebar-bg-color)`, content gets `background: var(--view-bg-color)`, no explicit border — let the color contrast do the work. Sidebar nav items look like boxed-list rows but without the card container (no radius, no divider lines, just hover/active background states).

## View switcher (segmented tabs)

Native: `AdwViewSwitcher` — pill-shaped segmented control, active tab gets `--accent-bg-color` background or an underline, inactive tabs are plain text.

Web version:
```css
.view-switcher {
  display: inline-flex;
  background: color-mix(in srgb, currentColor 7%, transparent);
  border-radius: 8px;
  padding: 3px;
  gap: 2px;
}
.view-switcher button.active {
  background: var(--card-bg-color);
  border-radius: 6px;
  box-shadow: 0 1px 2px rgb(0 0 0 / 10%);
}
```

## Toasts

Native: `AdwToast` — appears bottom-center, dark pill-shaped surface that stays dark in **both** light and dark app themes, auto-dismisses, optional single action button. Never stacks more than one at a time (new toast replaces old).

Web version: use the fixed `--toast-bg-color` / `--toast-fg-color` pair from `color.md` — not `--dialog-bg-color` or any other surface token, since those flip to a light value in light mode and would produce a white toast, which is wrong (libadwaita itself pins this value rather than linking it to a theme-following token, for exactly that reason).

```css
.toast {
  position: fixed;
  bottom: 24px;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 16px;
  border-radius: 999px;
  background: var(--toast-bg-color);
  color: var(--toast-fg-color);
  box-shadow: 0 2px 8px rgb(0 0 0 / 20%);
}
```

One action link max, auto-dismiss ~4s with a manual close.

## Switch

Native: `GtkSwitch` — a single on/off toggle with two CSS nodes (the track and the thumb/"slider"). Preferred over a checkbox for an immediate-effect binary setting (see `references/patterns-controls.md` for exactly when). GTK's own docs don't publish exact pixel dimensions for it, so treat the recipe below as an approximation of the native proportions, not a pixel-perfect reproduction.

```css
.switch { position: relative; display: inline-block; width: 40px; height: 24px; flex-shrink: 0; }
.switch input { position: absolute; opacity: 0; width: 0; height: 0; }
.switch .track {
  position: absolute;
  inset: 0;
  border-radius: 999px;
  background: color-mix(in srgb, currentColor 20%, transparent);
  transition: background-color 150ms ease-out;
}
.switch .track::before {
  content: "";
  position: absolute;
  top: 2px;
  left: 2px;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: #ffffff;
  box-shadow: 0 1px 2px rgb(0 0 0 / 20%);
  transition: transform 150ms ease-out;
}
.switch input:checked + .track { background: var(--accent-bg-color); }
.switch input:checked + .track::before { transform: translateX(16px); }
.switch input:focus-visible + .track { outline: 2px solid var(--accent-bg-color); outline-offset: 2px; }
```

Off state uses the same neutral translucent overlay as `--border-color` elsewhere (adapts to light/dark automatically, no separate dark-mode rule needed); on state uses `--accent-bg-color` — the same token as `.suggested-action` and the active view-switcher tab, since a switch turned on is exactly the kind of single active/primary thing the accent is reserved for (see Core principles in `SKILL.md`). Wrap the transition in `prefers-reduced-motion` like any other (see `spacing-layout.md`).

## Buttons

Three tiers, don't invent a fourth:
- **Flat** (default) — no background/border until hover, used for most actions, especially in header bars and toolbars.
- **`.suggested-action`** — filled with `--accent-bg-color`, used for exactly one primary action per view/dialog (e.g. "Save", "Continue"). Not for every button that seems important.
- **`.destructive-action`** — filled with `--destructive-bg-color`, for irreversible/dangerous actions only.

```css
.btn { border-radius: 6px; padding: 6px 12px; }
.btn.flat { background: transparent; }
.btn.flat:hover { background: color-mix(in srgb, currentColor 8%, transparent); }
.btn.suggested-action { background: var(--accent-bg-color); color: var(--accent-fg-color); }
.btn.destructive-action { background: var(--destructive-bg-color); color: var(--destructive-fg-color); }
```

## Icons

See `references/icons.md` for full guidance (symbolic vs. full-color, sizing, and — importantly — when the HIG says to use an icon at all vs. a text label). Short version: symbolic (single-color, ~16/24px) for anything in this component set; full-color only for the app's own icon or genuine content thumbnails.
