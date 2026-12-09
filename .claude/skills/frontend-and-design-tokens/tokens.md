# Design tokens

One source: `branding/tokens.json`. It holds the dark and light value of each token. The app CSS, the logo script and the paper all read it, so they cannot drift. Change a value there, never in a component.

Colors are CSS variables that hold space-separated RGB channels, declared in `frontend/src/styles/tokens.css` and mapped to Tailwind names in `frontend/tailwind.config.ts`. Because they are channels, opacity still works: `bg-ink/5`. The theme changes the variable values, so components never write a dark variant by hand.

| Token | Tailwind classes | Use it for |
|---|---|---|
| `viewer` | `bg-viewer` | The scan viewer surround. Same in both themes |
| `paper` | `bg-paper` | The page background |
| `surface` | `bg-surface` | Cards, inputs, menus |
| `raised` | `bg-raised` | Active row, hover, selected |
| `hairline` | `border-hairline` | Borders and dividers (`ink` at 8%) |
| `ink` | `text-ink` | Main text |
| `secondary` | `text-secondary` | Secondary text. The only quiet text allowed on `raised` |
| `muted` | `text-muted` | Meta and captions, on `paper` or `surface` only |
| `signal` | `text-signal`, `bg-signal`, `ring-signal` | The one accent: primary action, focus, links |
| `omitted` | `text-omitted` | "Seen but not said". Admin analysis only |
| `danger` | `text-danger` | Errors, with an icon and a text line |
| `confirm` | `text-confirm` | Saved and success, with an icon and a text line |
| `on-signal` | `text-on-signal` | Text on a `signal` fill |

Other tokens in `tailwind.config.ts`:

- **Radius:** one small control radius. No `rounded-2xl` or bigger.
- **Type:** weights 400 and 500 only. Sentence case. Tabular numbers for counts and ids (`tabular-nums`). System font stack with `font-optical-sizing: auto`, and JetBrains Mono for ids and numbers.
- **Motion:** short, one easing curve, color and opacity and transform only. Never required to understand a screen.

## Rules

1. **Use a token, never a raw value.** No `#hex`, no `rgb()`, no `text-[#333]`, no arbitrary values. If the color you need is not here, you probably need a different token, not a new color.
2. **The Tailwind default palette is gone.** `colors` is defined directly in `tailwind.config.ts`, not under `extend`, so `indigo-600` and `purple-*` do not compile. ESLint also bans `bg-gradient-*` and arbitrary colors.
3. **Name by job, not by look.** `danger`, not `red`.
4. **Flow one way.** Components read semantic tokens. Nothing in a component reads a raw palette value.
5. **Every token has a dark and a light value** in `tokens.json`.
6. **Contrast.** Text pairs reach 4.5:1 and UI pairs 3:1 in both themes. `tools/branding/check_contrast.py` runs over the token file in CI. `muted` and `omitted` as text are not allowed on `raised`.
7. **Do not use color alone** to carry meaning. Pair it with a shape, text or an icon.
8. **One meaning per color.** `signal` is action and focus. `omitted` is "seen but not said". `danger` and `confirm` are errors and saved states, and never sit side by side.

## Adding a token

1. Add the dark and light value to `branding/tokens.json`.
2. Add a contrast pair for it in `contrast_rules`.
3. Regenerate the CSS, then map it in `tailwind.config.ts`.
4. Run `tools/branding/check_contrast.py`.
5. Add a row to the table above and to `design-direction`.
