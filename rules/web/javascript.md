---
description: Plain JavaScript files - load the Eloquent JavaScript-based JS skill.
globs:
  - "**/*.js"
  - "**/*.mjs"
  - "**/*.cjs"
alwaysApply: false
---

Apply `javascript-eloquent`: `const`/`let`, strict equality, `??` / `?.`,
`async`/`await` with handled rejections, and no input mutation. Open the
chapter it maps to when semantics are in doubt.

Skip build output and vendored bundles (`dist/`, `www/`, `node_modules/`,
minified files). Don't edit generated code.
