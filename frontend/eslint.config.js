import js from "@eslint/js";
import reactHooks from "eslint-plugin-react-hooks";
import globals from "globals";
import tseslint from "typescript-eslint";

export default tseslint.config(
  { ignores: ["dist", "src/lib/api-types.ts"] },
  js.configs.recommended,
  ...tseslint.configs.recommended,
  {
    files: ["src/**/*.{ts,tsx}"],
    languageOptions: { globals: globals.browser },
    plugins: { "react-hooks": reactHooks },
    rules: {
      ...reactHooks.configs.recommended.rules,
      "@typescript-eslint/no-explicit-any": "error",
      "no-restricted-syntax": [
        "error",
        { selector: "Literal[value=/#[0-9a-fA-F]{3,8}\\b/]", message: "Use a colour token, not a hex value." },
        {
          selector: "Literal[value=/\\b(bg|text|border|ring|from|to|via)-(\\[|gradient)/]",
          message: "No arbitrary values and no gradients. Use the tokens.",
        },
        {
          selector:
            "Literal[value=/\\b(bg|text|border|ring)-(indigo|violet|purple|fuchsia|slate|zinc|gray|blue|red|green)-/]",
          message: "The default Tailwind palette is removed. Use the tokens.",
        },
      ],
    },
  },
  // One-way imports: app -> features -> components, lib. Features never import each other or app.
  {
    files: ["src/features/**/*.{ts,tsx}"],
    rules: {
      "no-restricted-imports": [
        "error",
        {
          patterns: [
            {
              group: ["../auth", "../auth/*", "../reader", "../reader/*", "../analysis", "../analysis/*", "../assignments", "../assignments/*"],
              message: "Features never import each other.",
            },
            { group: ["../../app/*"], message: "Features do not import from app." },
          ],
        },
      ],
    },
  },
  // Components and lib sit below features. They never import features or app.
  {
    files: ["src/components/**/*.{ts,tsx}", "src/lib/**/*.{ts,tsx}"],
    rules: {
      "no-restricted-imports": [
        "error",
        { patterns: [{ group: ["../features/*", "../app/*"], message: "Shared code does not import features or app." }] },
      ],
    },
  },
);
