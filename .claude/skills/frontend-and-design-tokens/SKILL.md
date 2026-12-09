---
name: frontend-and-design-tokens
description: "Use when building or styling UI in frontend/: design tokens, Tailwind, forms, the reader grid, the five states, accessibility."
---

# Frontend and design tokens

Start with `ui-ux-foundations` for a new screen (need, five states, structure). Use `design-direction` for the look. This skill is the working rules for React, Tailwind and the tokens.

## Defaults

- **Logic out of components.** Rules for sorting, validation, "all findings answered" and dates live in plain functions with tests. The component only draws.
- **One query hook per server query.** API types come from the generated OpenAPI file. Server data is not copied into local state.
- **Forms** keep field errors from the API next to the field. A form never loses what the person typed after an error.
- **Five states on every screen:** loading, empty, error, partial, success. Loading uses `role="status"`.
- **No UI library.** The parts in `components/` are small on purpose. Add a variant there before you add a dependency.
- **Features never import each other.** `app -> features -> components, lib`. ESLint `no-restricted-paths` enforces it.

## The reader grid

The reader form is a findings grid. Each row is one finding with three large choices: positive, negative, uncertain.

- Nothing is pre-selected. An unanswered row is marked and blocks submit.
- Each choice has its ring shape, a text label and a neutral fill. Never color alone (see `design-direction`).
- Targets are at least 44 px high with about 12 px padding. Every choice is reachable by keyboard, with a visible focus ring.
- Positive adds severity and confidence. Show them only after positive is chosen.
- The scan viewer pane stays deepest graphite in both themes.

## Design tokens

Read `tokens.md` when you add or change a color, type size, spacing, radius or animation. Values live in `branding/tokens.json`, and nowhere else.

## Make it look designed, not generated

Read `taste.md` when you design a new screen or restyle one.

## Layout and spacing

Use the page parts in `components/` so every screen has the same rhythm. Spacing is on a 4 px scale. Use logical properties (`ps-`, `pe-`, `ms-`, `text-start`) so the layout can flip for right-to-left later. No fixed pixel heights for text containers.

## Accessibility

- Every input has a visible label. Every icon-only button has an `aria-label`.
- Everything works with the keyboard, and the focus ring is visible.
- Text reaches 4.5:1 and UI parts 3:1 in both themes. `tools/branding/check_contrast.py` checks the token file.
- Follow the system theme, with no in-app toggle. Honour `prefers-reduced-motion` and `prefers-contrast`.
- Reserve space for images (`width` and `height`) so the page does not jump.

## Checklist for UI changes

- [ ] Looks right in light and dark.
- [ ] Looks right at 375 px and on a wide screen.
- [ ] Works with the keyboard only.
- [ ] No raw colors, no arbitrary values, no default Tailwind palette.
- [ ] Empty, loading, error, partial and success states exist.
- [ ] No answer is shown by color alone.
- [ ] You opened it in the running app with synthetic data.
