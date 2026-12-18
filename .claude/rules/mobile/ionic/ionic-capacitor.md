---
paths:
  - "**/capacitor.config.ts"
  - "**/capacitor.config.json"
  - "**/ionic.config.json"
  - "**/*.page.ts"
  - "**/*.page.html"
  - "**/*.page.scss"
  - "**/src/theme/**"
---
<!-- Generated from rules/mobile/ionic/ionic-capacitor.md by scripts/sync.py - edit the source, not this file. -->

This is an **Ionic + Capacitor** app. The Angular stack is the default.

- Ionic UI and Angular patterns: `ionic-angular` (start here), plus
  `ionic-expert` or `ionic-app-development` for components, theming,
  navigation and lifecycle.
- Native bridge, config, platforms and builds: `capacitor-app-development`,
  `capacitor-angular`. Adding or using plugins: `capacitor-plugins`.
- New app scaffolding: `ionic-app-creation`.
- Native folders (`ios/`, `android/`) here are Capacitor shells. Change them via
  Capacitor config and plugins, and run `npx cap sync` after web or plugin changes.

React Native and Expo are out of scope for this repository. Don't suggest them.
