# Sources and attribution

Every skill is either **vendored** (copied from an upstream repo at a pinned
commit by `scripts/vendor.py`) or **original** (written for this boilerplate).
Each vendored folder has its own `SOURCE.md` (upstream URL, commit, license,
modifications) and the upstream license file.

To update a vendored skill: bump its `sha` in `scripts/vendor.py`, run
`python3 scripts/vendor.py`, review the diff, then run `python3 scripts/sync.py`
and `python3 scripts/validate.py`.

## Vendored skills

| Skill | Path | Upstream | License | Modified |
|-------|------|----------|---------|----------|
| angular-developer | `skills/web/angular-developer` | [angular/skills](https://github.com/angular/skills) `angular-developer` | MIT (via angular/angular)¹ | no |
| angular-new-app | `skills/web/angular-new-app` | [angular/skills](https://github.com/angular/skills) `angular-new-app` | MIT (via angular/angular)¹ | no |
| frontend-design | `skills/web/frontend-design` | [anthropics/skills](https://github.com/anthropics/skills) `skills/frontend-design` | Apache-2.0 | no |
| webapp-testing | `skills/web/webapp-testing` | [anthropics/skills](https://github.com/anthropics/skills) `skills/webapp-testing` | Apache-2.0 | no |
| web-accessibility | `skills/web/web-accessibility` | [addyosmani/web-quality-skills](https://github.com/addyosmani/web-quality-skills) `skills/accessibility` | MIT | renamed; 1 link |
| core-web-vitals | `skills/web/core-web-vitals` | [addyosmani/web-quality-skills](https://github.com/addyosmani/web-quality-skills) `skills/core-web-vitals` | MIT | links |
| web-performance | `skills/web/web-performance` | [addyosmani/web-quality-skills](https://github.com/addyosmani/web-quality-skills) `skills/performance` | MIT | renamed |
| ionic-expert | `skills/mobile/ionic/ionic-expert` | [capawesome-team/skills](https://github.com/capawesome-team/skills) | MIT | no |
| ionic-app-development | `skills/mobile/ionic/ionic-app-development` | capawesome-team/skills | MIT | no |
| ionic-angular | `skills/mobile/ionic/ionic-angular` | capawesome-team/skills | MIT | no |
| ionic-app-creation | `skills/mobile/ionic/ionic-app-creation` | capawesome-team/skills | MIT | no |
| capacitor-app-development | `skills/mobile/ionic/capacitor-app-development` | capawesome-team/skills | MIT | no |
| capacitor-angular | `skills/mobile/ionic/capacitor-angular` | capawesome-team/skills | MIT | no |
| capacitor-plugins | `skills/mobile/ionic/capacitor-plugins` | capawesome-team/skills | MIT | no |
| swiftui-pro | `skills/mobile/ios/swiftui-pro` | [twostraws/SwiftUI-Agent-Skill](https://github.com/twostraws/SwiftUI-Agent-Skill) | MIT | trimmed |
| swift-concurrency-pro | `skills/mobile/ios/swift-concurrency-pro` | [twostraws/Swift-Concurrency-Agent-Skill](https://github.com/twostraws/Swift-Concurrency-Agent-Skill) | MIT | trimmed |
| compose-expert | `skills/mobile/android/compose-expert` | [aldefy/compose-skill](https://github.com/aldefy/compose-skill) `skills/compose-expert` | MIT | source receipts not bundled² |
| android-kotlin-architecture | `skills/mobile/android/android-kotlin-architecture` | [haidrrrry/compose-kotlin-agent-skills](https://github.com/haidrrrry/compose-kotlin-agent-skills) | MIT | references bundled; sample fix |

¹ `angular/skills` has no LICENSE file of its own. Its README says the content is
generated from `angular/angular` (`skills/dev-skills/`; the source commit is in
upstream `BUILD_INFO`), and angular/angular is MIT. That LICENSE ships with the skill.

² About 2.3 MB of androidx source "receipts" were left out. The skill's paths
point to the pinned upstream copy instead.

Pinned commits and exact modifications: see `scripts/vendor.py` and each folder's `SOURCE.md`.

## Original skills and guides (this repo)

| Item | Path | Grounded in |
|------|------|-------------|
| clean-code | `skills/shared/clean-code` | *Clean Code*, R.C. Martin. Principles paraphrased, chapter map only |
| clean-architecture | `skills/shared/clean-architecture` | *Clean Architecture*, R.C. Martin. Principles paraphrased, topic map only |
| pragmatic-programmer | `skills/shared/pragmatic-programmer` | *The Pragmatic Programmer* (20th anniv. ed.), Thomas & Hunt. Habits paraphrased, no tip list |
| git-workflow | `skills/shared/git-workflow` | Conventional Commits (<https://www.conventionalcommits.org/>) |
| security-basics | `skills/shared/security-basics` | OWASP guidance (Top 10, MASVS), platform security docs |
| testing-mindset | `skills/shared/testing-mindset` | General practice |
| javascript-eloquent | `skills/web/javascript-eloquent` | *Eloquent JavaScript* 4th ed., M. Haverbeke. Chapter links only (book text is CC BY-NC) |
| typescript-best-practices | `skills/web/typescript-best-practices` | TypeScript Handbook |
| angular-best-practices | `skills/web/angular-best-practices` | Angular's official AI rules ([best-practices.md](https://angular.dev/assets/context/best-practices.md), MIT) and [style guide](https://angular.dev/style-guide); topic coverage aligned with [angular.st Angular Best Practices](https://angular.st/en/expertise/angular-best-practices)³ |
| style-guide/* | `style-guide/` | Same as angular-best-practices |

³ angular.st's page describes their *Rules & Style Guide for AI and teams* but does
not publish it. Nothing from it is reproduced here. We use the same topic list
(modern APIs, forms, DI, signals, state, testing, performance, accessibility,
PWA, agentic workflows) and the file-type progressive-disclosure layout.

Books are cataloged in [`references/books/INDEX.md`](references/books/INDEX.md).
No book text, PDFs or exercises are included.

## Considered, not vendored

| Upstream | Why not | How to get it |
|----------|---------|---------------|
| [dpearson2699/swift-ios-skills](https://github.com/dpearson2699/swift-ios-skills) | **PolyForm Perimeter 1.0.0**: source-available, not open source, with a competing-use restriction we shouldn't pass on to every project that copies this boilerplate | Install per project after reviewing the license: `npx skills add https://github.com/dpearson2699/swift-ios-skills` |
| [AvdLee/SwiftUI-Agent-Skill](https://github.com/AvdLee/SwiftUI-Agent-Skill) (`swiftui-expert-skill`, MIT) | Overlaps `swiftui-pro`. We picked one SwiftUI skill, and swiftui-pro is ~10× smaller | `npx skills add https://github.com/AvdLee/SwiftUI-Agent-Skill` |
| [AvdLee/Swift-Concurrency-Agent-Skill](https://github.com/AvdLee/Swift-Concurrency-Agent-Skill) (MIT) | Overlaps `swift-concurrency-pro` | `npx skills add https://github.com/AvdLee/Swift-Concurrency-Agent-Skill` |
| [Meet-Miyani/compose-skill](https://github.com/Meet-Miyani/compose-skill) (MIT) | Overlaps `compose-expert` + `android-kotlin-architecture`. Stronger on KMP | upstream README |
| capawesome-team/skills: `capacitor-app-upgrades`, `ionic-app-upgrades`, `capacitor-platforms`, `capacitor-push-notifications`, `capacitor-in-app-purchases`, `capawesome-cloud`, migrations, MCP skills | Task-specific. Add when needed. (`ionic-react`, `ionic-vue`, `capacitor-react`, `capacitor-vue` are out of scope) | add a manifest entry in `scripts/vendor.py` |
| addyosmani/web-quality-skills: `web-quality-audit`, `seo`, `best-practices` | Not needed for the core set. Links to them point upstream | add a manifest entry in `scripts/vendor.py` |
| Vercel / React / Next skills, Callstack React Native skills, Expo skills | Outside the target stacks | - |
