import js from "@eslint/js";

const globales = Object.fromEntries(
  ["AbortSignal", "Request", "Response", "TextDecoder", "URL", "clearTimeout", "console", "document", "fetch", "process", "setTimeout"]
    .map((g) => [g, "readonly"]));

export default [
  { ignores: ["dist/", ".wrangler/"] },
  js.configs.recommended,
  { languageOptions: { globals: globales }, rules: { eqeqeq: "error", "no-eval": "error" } },
];
