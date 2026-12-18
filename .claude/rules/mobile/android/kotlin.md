---
paths:
  - "**/*.kt"
  - "**/*.kts"
---
<!-- Generated from rules/mobile/android/kotlin.md by scripts/sync.py - edit the source, not this file. -->

For **native Android** (Kotlin / Jetpack Compose):

- Compose UI, state, side effects, navigation, theming, performance:
  `compose-expert`.
- ViewModel / UiState / events, UDF, use cases, modules, coroutines and Flow,
  Hilt, Room: `android-kotlin-architecture`.
- Layering per `clean-architecture`, with the UI layer as a humble view.

Check AGP, Kotlin and Compose BOM versions (`gradle/libs.versions.toml`)
before using newer APIs. Verify with `./gradlew lint test` (and
`assembleDebug`), and say so if no device or emulator is available.

If the file is inside a Capacitor project (`android/` next to a
`capacitor.config.*`), it belongs to the native shell. Prefer
`capacitor-app-development` / `capacitor-plugins` guidance there.
