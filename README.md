# agent-skills

Personal collection of [Claude Code](https://claude.com/claude-code) skills, distributed as a
[plugin marketplace](https://docs.claude.com/en/docs/claude-code/plugin-marketplaces) so they can
be installed and updated with one command instead of a manual copy.

## Skills

- **[design-tips](./design-tips)** — applies Laurent Baumann's four fundamentals of visual design (Structure, Spacing, Rhythm, Contrast) whenever creating or reviewing a UI, webpage, artifact, or mockup.
- **[gnome-hig](./gnome-hig)** — applies the GNOME Human Interface Guidelines (GNOME HIG / libadwaita design language) to web apps, mockups, or native GTK4/libadwaita UI. (Previously its own repo, [gnome-hig-skill](https://github.com/augustofmarques/gnome-hig-skill); history preserved here.)
- **[kdenlive-em-camadas](./kdenlive-em-camadas)** — makes a video as a [Kdenlive](https://kdenlive.org) project in loose, editable layers (named tracks, titles whose words can still be changed, fades, guides), plus a finished MP4 when wanted. Needs Python 3, plus `ffmpeg` and `melt` from the system or from Kdenlive's Flatpak.
- **[video-narrado](./video-narrado)** — makes narrated videos about games, software, code or any subject, each in the look of its own subject (themes), with maps, comparisons, step-by-step footage, quotes, dates, numbers and code, from a script written as data to a Kdenlive project in layers and an MP4, in one or two languages. Needs PySide6, plus `ffmpeg` and `melt` as above.

## Install (recommended): as a plugin

Add this repo as a marketplace, then install whichever skill(s) you want:

```
/plugin marketplace add augustofmarques/agent-skills
/plugin install design-tips@augustofmarques-skills
/plugin install gnome-hig@augustofmarques-skills
/plugin install kdenlive-em-camadas@augustofmarques-skills
/plugin install video-narrado@augustofmarques-skills
```

(The marketplace registers as `augustofmarques-skills`, not `agent-skills` — Anthropic reserves
that exact name for its own official marketplaces.)

Claude Code pulls the plugin's skill in automatically — no cloning or copying files.
Run `/plugin marketplace update augustofmarques-skills` any time to pick up new commits, and
`/plugin uninstall <name>@augustofmarques-skills` to remove one.

## Install (manual): copy the skill folder

If you'd rather not add the marketplace, copy a skill straight into a skills directory Claude Code scans:

```bash
git clone https://github.com/augustofmarques/agent-skills.git
cp -r agent-skills/design-tips/skills/design-tips ~/.claude/skills/
```

- **Personal skill** (every project): `~/.claude/skills/<name>/`
- **Project skill** (one repo, shareable via git): `.claude/skills/<name>/` inside that repo

Restart Claude Code (or run `/reload-plugins`) afterward so the new skill gets indexed.

## Repo layout

Each skill is its own installable plugin:

```
<skill-name>/
  .claude-plugin/plugin.json   # plugin manifest (name, description, version)
  skills/<skill-name>/         # the actual skill: SKILL.md + references/scripts/assets/evals
```

`.claude-plugin/marketplace.json` at the repo root lists every plugin so `/plugin marketplace add`
can find them.
