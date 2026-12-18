---
paths:
  - "**/*.swift"
---
<!-- Generated from rules/mobile/ios/swift.md by scripts/sync.py - edit the source, not this file. -->

For **native iOS** (Swift / SwiftUI):

- Views, state, navigation, accessibility, performance and modern APIs: `swiftui-pro`.
- `async`/`await`, actors, `Sendable`, tasks, strict-concurrency errors:
  `swift-concurrency-pro`.
- Structure features per `clean-architecture`: humble views, logic in
  observable models or use cases, and IO behind protocols.

Check the deployment target and Swift version (project settings / `Package.swift`)
before using newer APIs. Verify with `xcodebuild` or `swift test`, and say so if
no simulator is available.

If the file is inside a Capacitor project (`ios/App/` next to a
`capacitor.config.*`), it belongs to the native shell. Prefer
`capacitor-app-development` / `capacitor-plugins` guidance there.
