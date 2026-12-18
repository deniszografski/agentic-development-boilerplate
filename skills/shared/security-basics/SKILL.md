---
name: security-basics
description: Baseline secure-coding habits for web and mobile - secrets, input validation, XSS and injection, authN/authZ, secure device storage, transport security, dependencies, safe logging, least privilege. Use when handling user input, auth, tokens, API keys, uploads, deep links, WebViews, local storage, or asked "is this secure", "security review".
metadata:
  kind: original
  roles: planner, implementer, verifier
---

# Security basics

A baseline, not a full security review. For anything touching payments, auth
protocols, cryptography or regulated data, tell the user that a specialist review
is warranted.

## Secrets

- Never hard-code secrets (API keys, tokens, passwords, signing keys) in source,
  tests, fixtures or docs. Read them from the environment or a secret manager.
- **Client code is public.** Anything shipped in a web bundle, an IPA/APK, a
  Capacitor `www/` folder or Angular `environment.ts` can be extracted. Only
  publishable keys go there (for example a restricted Maps key). Real secrets stay
  on a server.
- Keep `.env*`, keystores, provisioning profiles and service-account files
  git-ignored. If a secret was committed, rotate it, because deleting it from
  history is not enough.
- Don't print secrets in logs, errors, analytics or agent output.

## Input and output

- **Validate at trust boundaries** (HTTP handlers, deep links, intents, URL
  params, postMessage, file uploads, WebView bridges). Use allow-lists, types,
  lengths and ranges, and validate on the server even if the client validates.
- **Encode output for its context** (HTML, attribute, URL, JS, SQL, shell).
  Let frameworks do it:
  - Angular escapes interpolation and sanitizes bindings by default. Do **not**
    use `bypassSecurityTrust*` or `[innerHTML]` with untrusted data. Never build
    templates from user strings.
  - Use parameterized queries and ORM bindings. Never concatenate SQL.
  - Pass argument arrays to process APIs. Never interpolate into shell strings.
- Treat everything from the network, storage, the clipboard and other apps as
  untrusted, including your own API's responses.

## Authentication and authorization

- Authorize **every** request on the server, per resource (check object
  ownership to prevent IDOR). Hiding a button or an Angular route guard is UX,
  not security.
- Use vetted libraries and platform flows (OIDC/OAuth with PKCE for mobile/SPA).
  Don't hand-roll crypto, token formats or password hashing.
- Short-lived access tokens, rotating refresh tokens, and server-side logout or
  revocation.

## Storage on device

| Platform | Sensitive data (tokens, keys) | Never for secrets |
|----------|-------------------------------|-------------------|
| Web | HttpOnly, Secure, SameSite cookies set by the server | `localStorage`, `sessionStorage`, IndexedDB (readable by any XSS) |
| Ionic / Capacitor | Secure storage plugin backed by Keychain / Keystore | `@capacitor/preferences`, `localStorage` |
| iOS | Keychain with an appropriate accessibility class | `UserDefaults`, plist files |
| Android | Android Keystore / EncryptedFile, or the project's crypto wrapper | `SharedPreferences` (plain), external storage |

## Transport and platform

- HTTPS only. No cleartext exceptions in ATS (`Info.plist`) or the Android
  network security config without a documented reason.
- Content Security Policy on the web, and keep Capacitor's `allowNavigation`
  narrow.
- Validate deep link and universal / app link parameters like any other input.
  Verify app-link domains.
- WebViews: don't enable JS bridges or file access for untrusted content.
- Android: export only components that must be exported, and use explicit
  intents. iOS: request the minimum entitlements and permissions.

## Dependencies

- Prefer well-maintained, widely used packages, and check before adding one
  (activity, license, install scripts). Don't add a dependency for a few lines of
  code.
- Commit lockfiles. Run the ecosystem's audit (`npm audit`, Gradle dependency
  checks, SwiftPM advisories) when touching dependencies, and report findings
  rather than blindly upgrading majors.
- Never `curl | sh` or run unknown scripts as part of a task.

## Logging and errors

- Log enough to debug (operation, IDs, outcome), but not PII, tokens, passwords
  or full payloads.
- Show users generic error messages. Keep stack traces and internals out of UI
  and API responses.

## Agent review checklist

- [ ] No secrets in the diff, config or client bundles.
- [ ] All new inputs validated at the boundary. Outputs encoded by the framework.
      No `bypassSecurityTrust*`, raw `innerHTML` or string-built SQL or shell.
- [ ] Server-side authorization on every new endpoint or resource.
- [ ] Sensitive data stored in Keychain / Keystore / HttpOnly cookies only.
- [ ] No new cleartext or overly broad platform exceptions.
- [ ] New dependencies justified and audited.
- [ ] Logs and errors don't leak sensitive data.

Related skills: `pragmatic-programmer` (Stay Safe Out There, least privilege),
`git-workflow` (secret hygiene), and the platform skills for platform-specific APIs.
