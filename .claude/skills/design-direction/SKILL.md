---
name: design-direction
description: "Use before designing or restyling any screen, the logo or the banner: the five-line direction, the 12 colour rules, the token table and the pre-ship checklist, so the product does not look AI-made."
---

# Design direction

Adapted from `unslop` by Damir Sokolovsky ([@heydamir](https://x.com/heydamir)), licensed CC BY 4.0. Keep this credit in any copy or adaptation. It also draws on `ui-ux-foundations` and the colour and materials parts of `apple-design`.

Order of work: `ui-ux-foundations` (need, five states, structure), then this skill (look), then `unslop` as the audit on every finished screen. Run its checklist, and stop at its direction step to show the direction.

## Direction

- **Product.** A private site where radiologists record what they see on a scan, from the images alone, for a research study.
- **Character.** Calm, exact, a little austere. Never "clean", "modern" or "sleek".
- **World.** A reading room at night: graphite surfaces, the scan as the only bright thing.
- **Moments.** Two. The scan viewer, and in the admin analysis the one number the study is about: findings seen but not said.
- **Signature.** The ring. A filled ring is positive, an empty ring is negative, a dashed ring is uncertain. It echoes the CT gantry and the mascot Halqa, and it keeps its meaning with the color removed.

## The 12 colour rules

1. **No Tailwind default palette.** `tailwind.config` sets `colors` directly, not under `extend`. ESLint bans `bg-gradient-*`, `rounded-2xl` and bigger, and arbitrary colors.
2. **No** hue-to-hue gradients, gradient text, glow, glass blur on content, neon or grain.
3. **One neutral ramp,** graphite, chroma near zero, so surfaces cast no color next to the scan. Not pure black or white: dark is `#141415`, light is `#f5f5f6`.
4. **The viewer pane is always `#0f0f10`,** in light and dark. In the light theme the form beside it is soft grey, not white, to limit glare.
5. **One accent,** `signal` blue, for primary action, focus and links only. A few percent of the screen. One meaning per color.
6. **Color never carries meaning alone.** Positive, negative and uncertain use ring shape, a text label and a neutral fill. Hue is for the admin analysis only.
7. **Amber `omitted` has one meaning:** seen but not said. It is the one bright element on the analysis screen.
8. **Red `danger` and green `confirm`** only for errors and saved states, always with an icon and a text line, never next to each other.
9. **Hierarchy from size and weight,** not color. Weights 400 and 500, sentence case, tabular numbers. System font stack (`-apple-system`, "SF Pro", `system-ui`) with `font-optical-sizing: auto`, JetBrains Mono for ids and numbers. No uppercase tracked labels.
10. **Depth from surface steps and hairlines** in dark, small neutral shadows in light. A hairline is `ink` at 8%.
11. **Both themes from day one.** Follow the system setting, no in-app toggle. Each token has a dark and a light value. Honour `prefers-contrast` and `prefers-reduced-motion`.
12. **One scale in OKLCH source values** with sRGB output, never lightened or darkened on the fly. CI checks contrast over the token file.

## Tokens

Source of truth is `branding/tokens.json`. The table repeats it so you can see the jobs. Components read tokens only.

| Token | Dark | Light | Use |
|---|---|---|---|
| `viewer` | `#0f0f10` | `#0f0f10` | Scan viewer surround |
| `paper` | `#141415` | `#f5f5f6` | Page |
| `surface` | `#19191b` | `#ffffff` | Cards, inputs, menus |
| `raised` | `#232325` | `#ececee` | Active row, hover, selected |
| `hairline` | `ink` at 8% | `ink` at 8% | Borders, dividers |
| `ink` | `#ededed` | `#171717` | Text |
| `secondary` | `#a1a1a6` | `#525252` | Secondary text |
| `muted` | `#85858b` | `#6b6b70` | Meta, captions |
| `signal` | `#4da3ff` | `#1a62d6` | The one accent |
| `omitted` | `#f0a03c` | `#a85a00` | Seen but not said |
| `danger` | `#ff6b6e` | `#c9262b` | Errors |
| `confirm` | `#4ad968` | `#0b7a34` | Saved, success |

Contrast limits: `muted` and `omitted` as text go on `paper` or `surface`, never on `raised`. On `raised` use `secondary`. Primary button text is `on-signal` (`#0b0b0c` dark, `#ffffff` light). Borders are decorative, so inputs also get a `signal` focus ring that reaches 3:1 against both neighbours.

Text on the viewer uses `on-viewer` and `on-viewer-secondary`, because the viewer stays dark in the light theme. The `ring*` tokens are for the logo only.

## Materials and motion

- Translucency only for floating layers (menus, popovers), never for content, and never one translucent layer on another. With `prefers-reduced-transparency` make it solid.
- Motion shows a change of state. Color, opacity and transform only, one easing curve, a few short durations. With `prefers-reduced-motion`, cross-fade instead of slide.
- No looping motion, no bounce, no `transition-all`, no `hover:scale` on cards.

## Before you ship a screen

- [ ] The direction above is unchanged, and the two moments are the brightest things
- [ ] Only tokens. No hex, no arbitrary value, no default palette class
- [ ] Spacing on the 4 px scale, equal things equal size, edges aligned
- [ ] Positive, negative and uncertain read apart with color removed (test in grayscale)
- [ ] Blue and amber are the only chromatic accents on the analysis screen. Red and green appear only as alerts with an icon
- [ ] Contrast checked in both themes (`tools/branding/check_contrast.py`). Target size at least 44 px
- [ ] No gradient, glow, emoji, "New" badge, uppercase tracked label or exclamation mark
- [ ] Copy follows `writing-style`: plain, sentence case, no em dash
- [ ] Five states exist. Keyboard-only run passes at 320 px and 1440 px
- [ ] Checked with a colour-blind simulation. Radiologist testing on a real reading display is still open
- [ ] Template check: swap in another product's name. If the screen still fits, push the direction harder
