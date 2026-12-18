---
paths:
  - "**/*.js"
  - "**/*.mjs"
  - "**/*.cjs"
---
<!-- Generated from rules/web/javascript.md by scripts/sync.py - edit the source, not this file. -->

Apply `javascript-eloquent`: `const`/`let`, strict equality, `??` / `?.`,
`async`/`await` with handled rejections, and no input mutation. Open the
chapter it maps to when semantics are in doubt.

Skip build output and vendored bundles (`dist/`, `www/`, `node_modules/`,
minified files). Don't edit generated code.
