# Color

Source of truth: libadwaita's own CSS variables (https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/css-variables.html). These are the actual tokens shipped in GTK4 apps — reuse the names 1:1 in your CSS so the mapping stays obvious to anyone who knows GNOME.

## Setup

Define these as CSS custom properties, split light/dark. Simplest approach for a web app:

```css
:root {
  color-scheme: light dark;
  /* light values below */
}

@media (prefers-color-scheme: dark) {
  :root {
    /* dark values below */
  }
}
```

Or use a `[data-theme="dark"]` attribute on `<html>` if the user wants a manual toggle instead of following the OS — either works, the token names don't change.

## Accent colors

The accent is used sparingly: primary/active thing per view, not every element. Default is blue but libadwaita ships 9 selectable accents — pick one as the app's fixed brand accent, or let the user choose (GNOME lets people pick their system accent).

| Token | Light bg | Dark bg | fg (both) |
|---|---|---|---|
| `--accent-blue` | `#3584e4` | `#3584e4` | `#ffffff` |
| `--accent-teal` | `#2190a4` | `#2190a4` | `#ffffff` |
| `--accent-green` | `#3a944a` | `#3a944a` | `#ffffff` |
| `--accent-yellow` | `#c88800` | `#c88800` | `#ffffff` |
| `--accent-orange` | `#ed5b00` | `#ed5b00` | `#ffffff` |
| `--accent-red` | `#e62d42` | `#e62d42` | `#ffffff` |
| `--accent-pink` | `#d56199` | `#d56199` | `#ffffff` |
| `--accent-purple` | `#9141ac` | `#9141ac` | `#ffffff` |
| `--accent-slate` | `#6f8396` | `#6f8396` | `#ffffff` |

Generic semantic aliases to actually use in components (point these at whichever accent you picked):

```css
--accent-bg-color: var(--accent-blue);
--accent-fg-color: #ffffff;
```

## Semantic feedback colors

| Token | Light | Dark | fg |
|---|---|---|---|
| `--destructive-bg-color` | `#e01b24` | `#c01c28` | `#ffffff` |
| `--success-bg-color` | `#2ec27e` | `#26a269` | `#ffffff` |
| `--warning-bg-color` | `#e5a50a` | `#cd9309` | `rgb(0 0 0 / 80%)` |
| `--error-bg-color` | `#e01b24` | `#c01c28` | `#ffffff` |

Destructive = irreversible/dangerous action (delete, discard). Warning ≠ error: warning is "heads up," error is "this failed."

## Surface hierarchy (this is what creates GNOME's characteristic "flat depth")

| Token | Light | Dark | fg |
|---|---|---|---|
| `--window-bg-color` | `#fafafb` | `#222226` | `rgb(0 0 6 / 80%)` / `#ffffff` |
| `--view-bg-color` | `#ffffff` | `#1d1d20` | same pattern |
| `--headerbar-bg-color` | `#ffffff` | `#2e2e32` | same pattern |
| `--sidebar-bg-color` | `#ebebed` | `#2e2e32` | same pattern |
| `--card-bg-color` | `#ffffff` | `rgb(255 255 255 / 8%)` | same pattern |
| `--popover-bg-color` | `#ffffff` | `#36363a` | same pattern |
| `--dialog-bg-color` | `#fafafb` | `#36363a` | same pattern |

The pattern: window (outermost) is slightly off from view (content area), sidebar is a third distinct tone, cards/popovers sit on top with their own value. No single "gray" — each region gets its own step. This is most of what makes something read as "GNOME" even before you touch a single component.

Foreground color in light mode is consistently `rgb(0 0 6 / 80%)` (translucent near-black, not pure `#000`) — this softens contrast slightly, matching GTK's actual rendering. Dark mode foreground is plain `#ffffff`.

## Borders / shade

Don't use flat gray borders. Use a translucent-black overlay so it adapts automatically to light/dark:

```css
--border-color: color-mix(in srgb, currentColor 15%, transparent);
--card-shade-color: rgb(0 0 6 / 7%);   /* light */
--card-shade-color: rgb(0 0 6 / 36%);  /* dark */
```

`--card-shade-color` is what draws the hairline dividers between rows in a boxed list (see `components.md`) — not a `border-bottom` with a fixed gray.

## Ready-to-copy: full token set (bg + fg, light + dark)

Every table above only shows the *value*, not a declared custom property — and several components elsewhere in this skill (header bars, buttons, cards) reference the `fg` variant directly in CSS (e.g. `color: var(--headerbar-fg-color)`). Rather than transcribing each `fg` value out of the tables by hand, copy this block, which declares every bg/fg pair actually used across `components.md` and the other reference files, confirmed 1:1 against libadwaita's own `css-variables.html`:

```css
:root {
  color-scheme: light dark;

  --accent-bg-color: var(--accent-blue);
  --accent-fg-color: #ffffff;

  --destructive-bg-color: #e01b24;
  --destructive-fg-color: #ffffff;
  --success-bg-color: #2ec27e;
  --success-fg-color: #ffffff;
  --warning-bg-color: #e5a50a;
  --warning-fg-color: rgb(0 0 0 / 80%);
  --error-bg-color: #e01b24;
  --error-fg-color: #ffffff;

  --window-bg-color: #fafafb;
  --window-fg-color: rgb(0 0 6 / 80%);
  --view-bg-color: #ffffff;
  --view-fg-color: rgb(0 0 6 / 80%);
  --headerbar-bg-color: #ffffff;
  --headerbar-fg-color: rgb(0 0 6 / 80%);
  --sidebar-bg-color: #ebebed;
  --sidebar-fg-color: rgb(0 0 6 / 80%);
  --card-bg-color: #ffffff;
  --card-fg-color: rgb(0 0 6 / 80%);
  --popover-bg-color: #ffffff;
  --popover-fg-color: rgb(0 0 6 / 80%);
  --dialog-bg-color: #fafafb;
  --dialog-fg-color: rgb(0 0 6 / 80%);

  --card-shade-color: rgb(0 0 6 / 7%);
  --headerbar-shade-color: rgb(0 0 6 / 7%);

  /* toast is pinned dark in BOTH themes — libadwaita fixes this value rather
     than linking it to a surface token specifically to stop it flipping
     light in light mode. Reuses the "dark_3" step from the neutral ramp below. */
  --toast-bg-color: #3d3846;
  --toast-fg-color: #ffffff;
}

@media (prefers-color-scheme: dark) {
  :root {
    --destructive-bg-color: #c01c28;
    --success-bg-color: #26a269;
    --warning-bg-color: #cd9309;
    --error-bg-color: #c01c28;

    --window-bg-color: #222226;
    --window-fg-color: #ffffff;
    --view-bg-color: #1d1d20;
    --view-fg-color: #ffffff;
    --headerbar-bg-color: #2e2e32;
    --headerbar-fg-color: #ffffff;
    --sidebar-bg-color: #2e2e32;
    --sidebar-fg-color: #ffffff;
    --card-bg-color: rgb(255 255 255 / 8%);
    --card-fg-color: #ffffff;
    --popover-bg-color: #36363a;
    --popover-fg-color: #ffffff;
    --dialog-bg-color: #36363a;
    --dialog-fg-color: #ffffff;

    --card-shade-color: rgb(0 0 6 / 36%);
    --headerbar-shade-color: rgb(0 0 6 / 36%);

    /* --toast-bg-color / --toast-fg-color intentionally NOT redefined here — that's the point. */
  }
}
```

## Full palette (for illustrations, charts, avatars — not UI chrome)

5-step ramps, for when you need more than the semantic tokens above (e.g. a chart, a colored tag):

```
blue:   #99c1f1 #62a0ea #3584e4 #1c71d8 #1a5fb4
green:  #8ff0a4 #57e389 #33d17a #2ec27e #26a269
yellow: #f9f06b #f8e45c #f6d32d #f5c211 #e5a50a
orange: #ffbe6f #ffa348 #ff7800 #e66100 #c64600
red:    #f66151 #ed333b #e01b24 #c01c28 #a51d2d
purple: #dc8add #c061cb #9141ac #813d9c #613583
brown:  #cdab8f #b5835a #986a44 #865e3c #63452c
light:  #ffffff #f6f5f4 #deddda #c0bfbc #9a9996
dark:   #77767b #5e5c64 #3d3846 #241f31 #000000
```
