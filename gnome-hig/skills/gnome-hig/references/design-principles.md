# Design Principles

Source: developer.gnome.org/hig/principles.html. This is the philosophy layer — read it when a design decision isn't about a specific token or component, but about "should this even exist / should this be here."

## Design for People

Accommodate different physical abilities, cultures, and device sizes. Software should require little specialist knowledge. This underlies the other three principles below.

## Make it Simple

- The best apps do one thing well. Don't try to make an app/view suit every situation — focus on one type of experience.
- Don't overwhelm with too many elements at once; use progressive disclosure (menus, secondary views) instead of surfacing everything up front.
- Frequently used actions stay close at hand; less important actions go further away (a menu, a secondary view).

## Reduce User Effort

- If something can be done automatically, do it automatically — don't ask the user to configure what you can infer.
- Minimize the number of steps to complete a task.
- Reduce what people need to remember (recently-used lists, autosuggestions, tabs that keep state).
- Keep text short.

## Be Considerate

- Anticipate and prevent mistakes rather than only reacting to them.
- **Prefer undo over confirmation for destructive actions** — this is a specific, actionable rule referenced again in `patterns-feedback.md`. Confirmation dialogs get habitually clicked through; an undo toast actually gives people a way back.
- Don't interrupt or distract unnecessarily — respect the user's attention.

## How to apply this when the user asks for a specific piece

These principles are the "why" behind the more concrete rules elsewhere in this skill. When a specific request doesn't have a documented pattern (e.g. "how should this settings page flow"), fall back to these — particularly "make it simple" (one job per view) and "be considerate" (undo over confirm) — rather than inventing something arbitrary.

## UI styling — how much customization is appropriate

Source: developer.gnome.org/hig/guidelines/ui-styling.html. This is about restraint at the CSS/theming level, not any specific token's value — read it when the question is "should I add custom styling here at all," not "what value should this token have."

- Default to a light UI; dark is a reasonable default only for apps centered on rich visual content (a photo/video viewer). Otherwise respect the system-wide light/dark preference rather than forcing one — a per-app override is most justified for a text editor or something used for long, continuous sessions.
- Prefer the built-in style classes and tokens (the ones covered throughout this skill) over inventing new custom CSS — they already adapt correctly across light, dark, and high-contrast modes, which hand-rolled styling usually doesn't.
- Keep custom styling to the minimum needed: every bit of it is something that can silently break under a future theme, accessibility setting, or translation, in exchange for very little. Same "reduce effort" instinct as above, applied to the stylesheet itself rather than the layout.
- Never rely on color alone to convey a difference (state, category, etc.) — pair it with shape, icon, or text. Never use flashing/blinking elements (seizure risk).
- Test custom styling at high-contrast, same as any other UI decision (see `accessibility-keyboard.md`).
