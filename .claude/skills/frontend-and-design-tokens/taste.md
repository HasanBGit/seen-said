# Make it look designed, not generated

New screens must not look like generic AI output. The test: if someone could say "an AI made this" at first glance, it fails. The direction, the rules and the checklist are in `design-direction`.

**Process (do it in this order):**
1. **Read the design DNA first.** Open the tokens, two screens that are close to yours, and the shared parts in `components/`. Note the spacing rhythm, type sizes, density and how states look.
2. **Reuse before you invent.** Use existing parts. A new part needs a reason.
3. **Keep to the direction.** Calm, exact, a little austere. The scan is the only bright thing.
4. **Build with real content.** Real finding names from the catalogue, real empty states. Not "Lorem ipsum" or "Item 1".
5. **Check against the list below**, then in the browser at phone width, wide width, light and dark.

**Skills.** Use `ui-ux-foundations` first, then `unslop` as the audit pass on every screen (stop at its direction step and show it). Use `anti-ui-slop` in Code mode to extend the look to a new page, and `apple-design` for materials, motion and reduced motion. Whatever the skill says, the tokens are the limit.

**Avoid:**
- Everything centered, everything in a card grid, every card the same size. Give the page a hierarchy: one main thing, supporting things, quiet things.
- A thick colored border on one side of a rounded card.
- Gradients, glow, glass blur on content, neon, grain and decorative blobs.
- Pills and badges that say "New" or "Live" without a real status behind them.
- Identical radius and padding on everything. Put more space around groups than inside them.
- Wide letter-spacing on uppercase labels. Use sentence case.
- Icons on every line and emoji as decoration.
- Fade-in on everything. Motion shows a change of state. It does not decorate.
- Stock or generated illustrations where a real scan slice, chart or number would say more.
- Vague copy. Say what the thing does.

**Aim for:** clear type sizes with real contrast between title, body and caption; tabular numbers in tables; aligned edges; density that fits the job (the reader form should be calm and large, the admin tables can be dense); states for default, hover, focus, disabled, loading, empty and error; one accent used sparingly.

**The two moments.** The scan viewer, and on the admin analysis screen the one number the study is about: findings seen but not said. Everything else stays quiet so those two read at once.
