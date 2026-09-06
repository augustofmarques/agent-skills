# gnome-hig

A [Claude Code](https://claude.com/claude-code) skill that applies the **GNOME Human Interface Guidelines** (GNOME HIG / libadwaita design language) to web apps, mockups, or native GTK4/libadwaita UI.

Ask Claude for a "GNOME-style", "libadwaita", "Adwaita", or "Linux desktop native" interface — or ask it to review existing UI against the GNOME HIG — and it will consult this skill automatically.

## What it covers

- **Color** — libadwaita's named color tokens (accent, destructive, success, warning, window/view/card/sidebar surfaces), light + dark values, wired as CSS custom properties.
- **Typography** — font stack, type scale, weight usage, style rules (no italics, no all-caps), correct Unicode punctuation.
- **Spacing & layout** — the 6px base unit, corner radii, content-width clamping, adaptive breakpoints.
- **Components** — header bars, boxed lists, sidebar navigation, view switchers, toasts, switches, buttons (flat / suggested-action / destructive-action).
- **Container patterns** — windows, popovers, utility panes (including the undocumented-but-real bottom-panel convention used by GNOME Builder), grid/list/column views, selection & edit modes.
- **Navigation patterns** — choosing between a view switcher, sidebar, tabs, or drill-down browsing.
- **Feedback patterns** — toast vs. banner vs. dialog vs. notification vs. empty state, with the HIG's "prefer undo over confirmation" rule.
- **Controls** — switch vs. checkbox vs. radio vs. drop-down vs. slider vs. spin button, menus, search, overlaid (OSD) controls, and a command-palette recipe explicitly extrapolated from documented patterns (with a shortcut-collision warning for `Ctrl+Shift+P`).
- **Icons** — symbolic vs. full-color, sizing, and when the HIG says to use an icon at all.
- **Accessibility & keyboard** — accessible names, pointer/touch guidance, access keys, and the full standard-shortcuts reference table.
- **Design principles & writing style** — the philosophy behind the concrete rules, plus GNOME's capitalization/tone conventions for UI copy.

The skill is explicit about where it's extrapolating beyond the documented HIG (command palettes, AI-assistant side panels, IDE-style bottom panels) rather than presenting invented conventions as official rules.

## Install

This skill now lives in the [agent-skills](https://github.com/augustofmarques/agent-skills) monorepo as an installable plugin. As a plugin:

```
/plugin marketplace add augustofmarques/agent-skills
/plugin install gnome-hig@augustofmarques-skills
```

Or copy the skill folder manually:

```bash
git clone https://github.com/augustofmarques/agent-skills.git
cp -r agent-skills/gnome-hig/skills/gnome-hig ~/.claude/skills/
```

- **Personal skill** (available in every project): `~/.claude/skills/gnome-hig/`
- **Project skill** (available only in one repo, shareable with a team via git): `.claude/skills/gnome-hig/` inside that repo

After adding it manually, run `/reload-plugins` in Claude Code (or restart the session) so it gets indexed.

## Sources

Built from [developer.gnome.org/hig](https://developer.gnome.org/hig) and [libadwaita's CSS variables reference](https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/css-variables.html).

## License

MIT — see [LICENSE](LICENSE).
