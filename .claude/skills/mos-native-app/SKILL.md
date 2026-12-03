---
name: mos-native-app
description: Native and cross-platform mobile apps (React Native/Expo, Flutter, Swift/SwiftUI, Kotlin/Android): project health, build configuration, permissions, offline behaviour, device testing and release builds, preserving the existing app.
argument-hint: "[platform or feature]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Native App

Read .claude/mos/policy/core-policy.md first and follow it.

Web apps and installable web apps belong to `app-store-ready` and `mobile-check`. Use the platform skills visible in this session (for example an Xcode or SwiftUI skill) when they help.

## Inspect (read-only)
1. Detect the stack: Expo or bare React Native (`app.json`, `eas.json`), Flutter (`pubspec.yaml`), iOS (`*.xcodeproj`, `Package.swift`), Android (`build.gradle`). Record SDK versions, the minimum OS versions, bundle and package IDs, and the build tools installed on this computer.
2. Check: requested permissions against features that actually use them, with clear purpose strings; secrets or API keys compiled into the app (anything in the app bundle is public); deep links; offline and poor-network behaviour; crash reporting; accessibility labels and dynamic text size; outdated or end-of-life SDK versions.
3. Run what can run here: install, type-check, unit tests, lint, and a simulator or emulator build when the tools exist. iOS builds need macOS with Xcode: on other computers report iOS builds as NOT RUN and suggest a cloud build service the project already uses (for example EAS).

## Change (only with approval)
4. Implement approved features in the app's existing architecture and design language. Native module, permission, bundle ID, signing and SDK changes are approval checkpoints.
5. Test on a simulator or emulator at a small and a large screen size, and on a real device when the developer can. Report exactly which devices and OS versions were used.
6. Release builds and store submission: prepare the steps and the store checklist with `app-store-ready`; the developer signs and submits from their own accounts. Never claim store approval.

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
