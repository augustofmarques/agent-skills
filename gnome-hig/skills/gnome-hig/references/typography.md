# Typography

## Font stack

Native GTK4/libadwaita apps use **Adwaita Sans** for UI text and **Adwaita Mono** for code/logs (these replaced Cantarell as the default system font in newer GNOME; Cantarell is still the font you'll see on most currently-shipping systems, so treat it as the safe fallback rather than the primary choice).

For a web app — none of these are preinstalled outside Linux/GNOME, so build a real fallback chain rather than assuming the font loads:

```css
--document-font-family: "Adwaita Sans", "Cantarell", "Inter", system-ui, -apple-system, sans-serif;
--monospace-font-family: "Adwaita Mono", "Cantarell Mono", "JetBrains Mono", ui-monospace, monospace;
```

If pixel-accurate GNOME look matters (not just "in the spirit of"), self-host Adwaita Sans/Mono — they're open-licensed (OFL) and available from GNOME's gitlab. Otherwise the fallback chain above reads close enough for most purposes and costs nothing.

## Sizing

libadwaita's document font is `12pt` (~16px) by default — this is body text size, not a small/compact default. Don't undersize body copy relative to this.

Rough type scale used across GNOME apps (adapt to your app's needs, not a strict spec):

| Role | Size | Weight |
|---|---|---|
| Window/dialog title (headerbar) | 1rem (~15–16px) | Bold (600) |
| Page/view title | 1.4–1.6rem | Bold (700) |
| Section/group heading | 1rem | Bold (700), often also slightly dimmed via `--dim-opacity` |
| Body | 1rem | Regular (400) |
| Row subtitle / secondary text | 0.9rem | Regular (400), dimmed |
| Caption / metadata | 0.8rem | Regular (400), dimmed |

"Dimmed" = apply `opacity: 0.55` (the `--dim-opacity` token) to secondary text rather than a separate lighter gray color — keeps it correct in both light and dark automatically.

## Weight usage

GNOME uses weight, not size, to establish most hierarchy — a section heading is often the *same size* as a title bar but bold vs regular. Avoid reaching for font-weight 300/500 variants; GNOME text is essentially two weights in practice: regular (400) and bold (700), plus semibold (600) reserved for the header bar title specifically.

## Style don'ts

- Don't use italic/oblique for UI text — the HIG calls it out specifically as visually more complex and distracting relative to weight-based emphasis.
- Don't use all-caps for labels or headings — weight and size carry the hierarchy instead (see Weight usage above).
- Never hard-code a font-size in `px`/`pt` for body-adjacent text; use the type scale/roles above (or the standard style classes below) so text scales correctly with the user's system font-size setting.

## Standard style classes (native GTK4/libadwaita)

Native apps get nine predefined style classes for consistent type roles across every GNOME app: `body`, `caption`, `caption-heading`, `heading`, `title-1` through `title-4`, and `large-title`. When building a native GTK4/libadwaita companion to a web app, map to these instead of ad hoc font-size/weight combinations — it's what keeps text visually consistent with the rest of GNOME, and (like the CSS custom properties on the web side) means an OS-level type-scale or accessibility change is inherited for free instead of silently ignored.

## Typographic characters

Use real Unicode characters instead of their ASCII approximations — it reads as considered rather than sloppy, and native GNOME apps are consistent about this: curly quotes (' ' " ") not straight ones, an actual ellipsis character (…) not three periods, × for multiplication rather than a lowercase x, and a real en/em dash (–/—) rather than a hyphen doing double duty.
