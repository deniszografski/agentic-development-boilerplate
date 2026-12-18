---
paths:
  - "**/.env*"
  - "**/environment*.ts"
  - "**/capacitor.config.*"
  - "**/google-services.json"
  - "**/GoogleService-Info.plist"
  - "**/*.xcconfig"
  - "**/gradle.properties"
  - "**/local.properties"
---
<!-- Generated from rules/shared/secrets-and-config.md by scripts/sync.py - edit the source, not this file. -->

This file may hold secrets or environment-specific config. Load `security-basics`.

- Never write real secrets here or echo existing values into chat, logs or commits.
- Anything in `environment*.ts`, `capacitor.config.*` or an app bundle is public
  once shipped. Only publishable keys belong there.
- Check that secret-bearing files are git-ignored before staging anything
  (`git-workflow`).
