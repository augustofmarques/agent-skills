---
name: design-tips
description: Apply Laurent Baumann's four fundamentals of visual design — Structure, Spacing, Rhythm, and Contrast — whenever creating or reviewing any UI, webpage, artifact, mockup, dashboard, slide, or other visual layout. Use this for concrete checks like spacing consistency, image/text centering technique, line length for readability, heading-size ratios, type-weight pairing, and color contrast ratios, and also as a lens for "why does this look off" or "make this look more polished/professional" requests — even when the user doesn't name a specific principle. Trigger on any request to design, redesign, lay out, tidy up, or critique a visual interface, not just ones that say "design tips" explicitly.
---

# Design Tips: Structure, Spacing, Rhythm, Contrast

Source: Laurent Baumann's "Design Tips" (https://lobau.io/design-tips/). Four fundamentals that make a layout easy to absorb and pleasant to look at. The unifying idea: **good design lowers cognitive load** — it's not decoration bolted on afterward, it falls out of getting the organization, spacing, repetition, and differences right. If a design needs a coat of "polish" to look good, the more durable fix is usually to fix the structure or spacing underneath it, not to add visual flourish.

Use these four as a lens, in this order, whenever you build or critique a layout:

1. **Structure** — is the information grouped and sequenced so it can be absorbed at a glance before its details?
2. **Spacing** — are the gaps between things consistent and doing their job?
3. **Rhythm** — is there a repeated system (colors, type, spacing units) instead of one-off choices, and does the text set at a readable measure?
4. **Contrast** — where you *want* a difference (hierarchy, a CTA, a heading), is it clear? Where you *don't* (icon vs. text weight), is it absent?

Don't treat this as a checklist to run mechanically after the fact — apply it while composing the layout. If a task only touches one of these (e.g. "fix the line length in this paragraph"), just fix that one; you don't need to audit all four.

## 1. Structure

Structure is what lets someone perceive the whole before the parts — "you see the toolbar *before* you can discern any individual tool in it." A page reads well when related content is grouped into sections, and those sections are ordered in the sequence the reader actually needs them.

**How to apply it:**
- Before laying out visually, group the content logically first. For a registration page: headline → who's presenting → logistics (when/where) → call to action, each as a distinct visual group.
- Each group should be visually legible as a group (via spacing, alignment, or a container) before you worry about how any individual element inside it looks.
- If a layout "feels cluttered" or "hard to scan," the fix is almost always regrouping/reordering content, not shrinking fonts or adding borders.

## 2. Spacing

Spacing arranges elements to direct attention, build hierarchy, and keep things legible. The core rule: **the space must flow** — consistent gaps read as intentional and calm; irregular gaps read as noise and pull attention away from the content itself. When two adjacent gaps are almost-but-not-quite equal, viewers register the discrepancy as a mistake even if they can't name it — so make gaps *exactly* equal or deliberately different, never close-but-off.

**Concrete techniques:**
- **Centering an image in a frame:** leave a margin of at least half the image's shortest dimension — a smaller margin reads as cramped.
- **Vertically centering text:** center on the *x-height* (the height of a lowercase letter like "x"), not the full bounding box including ascenders/descenders/line-height padding — centering on the box makes text look low.
- **Text inside a shape (button, badge, pill):** apply equal padding on all four sides — top, bottom, left, right — relative to the text's actual ink, not its font-box.
- **Centering a polygon/icon inside a circle or frame:** center the circle that passes through the polygon's points, not the polygon's bounding box — bounding-box centering makes angular shapes look off-center.
- **Nested rounded rectangles** (a card inside a card, a badge inside a button): scale the inner corner radius so the band width between the two edges stays constant all the way around — `inner_radius = outer_radius - band_width`, not an arbitrary smaller radius.

## 3. Rhythm

Rhythm keeps a viewer engaged by mixing variety with a consistent underlying system, and gives directional cues through repetition.

**Repetition as a system:**
- Reuse the same colors, shapes, and text styles across a design instead of inventing new ones per-section — this is what makes disparate content feel like one coherent product.
- Use repeated "book-end" elements (a rule, an icon, a label style) to signal where a section starts and ends.
- When a project has more than a couple of these repeated choices, write them down as an explicit mini design system (a short palette + type scale + spacing scale) rather than eyeballing consistency by memory.

**Reading rhythm (text measure):**
- Aim for **8–12 words per line** in main body text — this is the line length that lets eyes track without losing their place or feeling cramped.
- Aim for **5–6 words per line** in sidebars, captions, or other narrow secondary text.
- Vary sentence and paragraph length rather than writing uniform blocks — monotony in text rhythm is as tiring as monotony in visual rhythm.
- Avoid justified text unless someone is going to manually fix the rag (hyphenation, spacing) — unrefined justification creates uneven word-spacing "rivers." Left-aligned is the safer default.

## 4. Contrast

Contrast uses *difference* to attract attention, build hierarchy, and evoke emotion — deliberately, where you want it. Its counterpart matters just as much: eliminate *unintentional* contrast, i.e. differences the viewer will notice but that carry no meaning.

**Color contrast:**
- Keep a contrast ratio of **4.5:1 or higher** between text and its background (WCAG AA for normal text) — this isn't just an accessibility checkbox, it's what keeps text legible for everyone in bright light or on cheap displays. Check it whenever you pick a text/background color pair, not just for body copy.

**Text size contrast:**
- Use size differences deliberately as a structuring tool between heading levels (h1/h2/h3/body) — pick a ratio and apply it consistently across the whole hierarchy rather than picking sizes ad hoc per page.
- As heading level increases (h1 → h2 → h3), it's fine — often better — to *decrease* weight slightly alongside decreasing size, since a very large bold heading and a slightly-smaller equally-bold one don't feel as distinct as a size+weight combination.

**Text weight contrast:**
- When pairing two weights of a typeface (e.g. body + emphasis, or heading + subheading), **skip one weight** rather than choosing adjacent ones — pair Regular with Semibold or Bold, not Regular with Medium. Adjacent weights (Regular/Medium) look like a rendering inconsistency rather than an intentional pairing.

**Unintentional contrast (the one to eliminate):**
- Match icon stroke thickness to the surrounding text's stroke weight. A thin icon next to bold text (or vice versa) reads as visually discordant even to viewers who can't articulate why.
- The general test: good execution of contrast is "invisible" — the viewer notices the hierarchy it creates, not the technique. If a mismatch is noticeable as a *flaw* rather than as a meaningful difference, it's unintentional contrast and should be removed.

## Applying this without over-indexing

These are fundamentals, not a rigid spec — a design can violate one rule in service of another (e.g. a deliberately tight line-length in a pull-quote for effect) and still be doing something intentional. Use judgment about which of the four is actually load-bearing for the task at hand, and don't force numeric rules (8–12 words/line, 4.5:1 contrast, skip-a-weight) onto a case where the user has a specific brand constraint that overrides them — surface the tension rather than silently picking one side.
