---
description: When editing tests on any platform, apply the testing-mindset skill.
globs:
  - "**/*.spec.ts"
  - "**/*.test.ts"
  - "**/e2e/**"
  - "**/*Tests.swift"
  - "**/*Test.swift"
  - "**/src/test/**/*.kt"
  - "**/src/androidTest/**/*.kt"
alwaysApply: false
---

You are editing tests. Load the `testing-mindset` skill: test behavior through
public APIs, keep tests deterministic, and reproduce bugs with a failing test first.

Never weaken or delete an assertion just to make a test pass. Report the exact
commands you ran and their results.
