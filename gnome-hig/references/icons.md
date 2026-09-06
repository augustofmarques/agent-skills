# Icons

Source: GNOME HIG's own icon guidelines (developer.gnome.org/hig/guidelines/ui-icons.html and .../app-icons.html), not just the libadwaita implementation layer.

## Two styles — pick based on role, not preference

**Symbolic** — simple, monochrome, single-color (recolored via `currentColor`/CSS). This is what almost all *UI* icons should be: buttons, menu items, list-row leading/trailing icons, toolbar actions, status indicators.
- Native size: 16×16px SVG.
- Only scale to exact multiples: 16, 32, 64, 128. Anything else renders fuzzy — don't arbitrarily set `font-size: 22px` on an icon font, pick a supported step.
- Drawn with ~2px strokes for main features (1px avoided where possible), no perspective, orthogonal view only.

**Full-color** — colorful, detailed, used only where the icon itself is meant to be the focus of attention: the app icon, file/folder icons in a file-manager-like view. Not for ordinary UI chrome.
- Native size: 128×128px SVG, sharp when scaled in multiples of 128 (256, 512). Can go down to 64 or 32 but not advised smaller than that.

**Rule of thumb for a web app: default to symbolic (single-color, small) for anything inside a toolbar, header bar, button, or list row. Reach for full-color only for the app's own icon/logo, or a genuine file/content thumbnail.**

## When to recommend an icon at all

The HIG is explicit here and it's the part most designers skip: **only use icons whose meaning is already commonly recognized.** That recognized set is small — search, menu (hamburger), back/forward, share, settings (gear), close (×), add (+), delete/trash, and a handful of others. Outside that set, a novel icon is usually decoded slower than a text label, or not at all.

So when implementing something with this skill and an icon is involved, the recommendation to make is:
- **Common, unambiguous action** (search, close, back, menu, share, settings) → icon alone is fine, especially in a header bar or toolbar where space is tight.
- **Less universal action** (anything domain-specific, or a custom feature) → pair icon + text label, don't rely on the icon alone. If forced to choose one, prefer the text label.
- **Never invent an icon for an uncommon concept and ship it unlabeled** just because it looks tidy — that's the single most common way a "GNOME-style" web UI ends up less usable than the actual GNOME apps it's copying.

## Practical web substitute

There's no bundled Adwaita icon set here, so use a similarly restrained line-icon library — **Lucide** is a reasonable stand-in where it's available (consistent ~2px stroke, single color via `currentColor`, no filled/multicolor variants to accidentally mix in). Don't assume it's already loaded, though — check the current environment/project first (an npm dependency, a CDN `<script>` already on the page) rather than referencing it unconditionally; a plain static HTML file, a non-React project, or a native GTK companion app won't have it. Keep icon usage to one library throughout — mixing Lucide with an emoji or a different icon set's style is an instant tell that breaks the flat, consistent look.

```css
.icon {
  width: 16px;   /* or 24px if paired with larger touch targets */
  height: 16px;
  color: currentColor; /* inherits button/text color, incl. accent when active */
}
```

If nothing's available to pull in, inline the SVG directly rather than reaching for an icon font or emoji — a single `currentColor`-stroked path costs nothing to add and keeps the "one library" rule trivially true since it's not really a library at all:

```html
<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <!-- one path per icon, sourced from Lucide's own SVGs (MIT-licensed) or drawn to the same ~2px-stroke style -->
</svg>
```

## Naming convention (for reference, if building anything that reads system icon themes)

Freedesktop icon spec names, symbolic variants get a `-symbolic` suffix (e.g. `open-menu-symbolic`, `edit-delete-symbolic`). Not relevant for a pure web app, but matters if the same design language needs to also work in a native GTK companion app later.
