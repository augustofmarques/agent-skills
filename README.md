# agent-skills

Personal collection of [Claude Code](https://claude.com/claude-code) skills.

## Skills

- **[design-tips](./design-tips)** — applies Laurent Baumann's four fundamentals of visual design (Structure, Spacing, Rhythm, Contrast) whenever creating or reviewing a UI, webpage, artifact, or mockup.
- **[gnome-hig](./gnome-hig)** — applies the GNOME Human Interface Guidelines (GNOME HIG / libadwaita design language) to web apps, mockups, or native GTK4/libadwaita UI. (Previously its own repo, [gnome-hig-skill](https://github.com/augustofmarques/gnome-hig-skill); history preserved here.)

## Installing a skill

Copy the skill's folder into `~/.claude/skills/`:

```bash
git clone https://github.com/augustofmarques/agent-skills.git
cp -r agent-skills/design-tips ~/.claude/skills/
```

Or install the packaged `.skill` file from a skill's own releases/artifacts, if available.
