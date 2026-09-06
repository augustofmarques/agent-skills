# Feedback patterns

Source: developer.gnome.org/hig/patterns/feedback/*. Covers the different ways an app communicates state or asks for a response, and — importantly — which one fits which situation, since picking the wrong one (a dialog where a toast would do) is a common way to make an interface feel heavier than intended.

## Decision guide: which feedback pattern?

| Situation | Use |
|---|---|
| One-time event while the app is in use (e.g. "file saved", offer to undo a delete) | **Toast** |
| Ongoing state that persists until resolved (offline, read-only, metered connection) | **Banner** |
| Message useful even when the app isn't focused/open | **Notification** (system-level, out of scope for a web app in most cases) |
| Must interrupt and block until the user responds | **Dialog** (last resort — see below) |
| Content area is empty (no results, empty folder, first run) | **Placeholder / empty state** |

## Dialogs — use sparingly

Two kinds:

- **Alert dialogs** — a message/question with 1–3 buttons. Includes:
  - *Confirmation dialogs*: confirm before a destructive action. **Prefer undo (via a toast) over a confirmation dialog** — people habitually click through confirmations without reading them, whereas undo actually lets them recover. Only use a confirmation dialog when undo genuinely isn't possible.
  - *Error dialogs*: single button, dismiss. Avoid where possible — a toast is often a better fit for non-critical errors.
- **Action dialogs** — present options/info before an action executes (Print, Save-as style). Prefer inline controls in the main view over an action dialog when feasible (e.g. compose email inline, not in a popup).
  - Has a header bar + heading describing the action + two primary buttons (affirmative + cancel).
  - Label the affirmative button with a specific verb — *Save*, *Print* — never a generic *OK*/*Done*.
  - If the user must choose required options first, keep the affirmative button disabled until they have.

General dialog rules:
- Never pop one up unexpectedly — only in direct response to a deliberate user action.
- Always modal to a parent window.
- Cancel button comes first (left, in LTR locales), affirmative second.
- Return key activates the affirmative button — *unless* that action is destructive/irreversible, in which case don't bind Return to it at all.
- Esc activates cancel.

## Placeholder pages (empty states)

Two styles:
- **Illustration** (colorful graphic) — for a main view's *first-run* empty state only. Sets a positive tone, can address the user directly.
- **Symbolic** (simple monochrome icon) — for any other empty space that would normally hold content: empty folder, empty search results, empty list. Keep it subtle — neutral tone, default icon color, don't compete for attention.

Always include a heading describing the empty state ("Empty Folder", "No Results"). A short description with next-step guidance helps ("Use the **+** button to add items"). For first-run illustration placeholders, a call-to-action button using the suggested-action style is appropriate.

## Toasts

Short label, optional single action button, always dismissible, always transient (not for ongoing state — that's a banner). Positioned bottom-center of the window, never over a specific area. Title uses the **informal heading style** (see `writing-style.md`) — a real short sentence, sentence-capitalized, bold.

## Banners

A persistent strip at the top of a view, single title + optional button, does not auto-hide. For ongoing states only ("Working offline", "Metered network — automatic updates paused", "Unlock to change settings") — not for one-time events (use a toast) or content that needs system-wide visibility while the app isn't open (use a notification). Title style: same informal heading style as toasts, short and factual — avoid long explanations.

## Notifications, progress bars, spinners, tooltips (brief)

- **Notifications**: for messages relevant even when the app isn't the focused window. For a web app this usually maps to the browser Notifications API rather than anything in-page — treat as out of scope unless the user specifically wants that.
- **Progress bars / spinners**: use a determinate progress bar whenever you can compute a percentage; fall back to an indeterminate spinner only when you genuinely can't estimate progress. Don't block the whole UI for an operation that can run in the background.
- **Tooltips**: short, supplementary — never the only place an important instruction lives. Should not repeat a visible label verbatim; add information the label doesn't already convey.
