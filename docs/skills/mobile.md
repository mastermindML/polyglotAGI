---
name: mobile
description: Phone and tablet applications.
languages: Swift, Objective-C, Kotlin, Java, Dart, TypeScript
---

# Mobile

Phone and tablet applications.

| Area | Languages | Used for |
|---|---|---|
| Apple | Swift, Objective-C | iOS and iPadOS |
| Android | Kotlin, Java | Phones and tablets |
| Both | Dart (Flutter), TypeScript (React Native) | One codebase |

## Rules for the code

- Work without a network and recover when it returns.
- Keep slow work off the main thread.
- Ask for a permission when it is needed, and work without it if refused.
- Store credentials in the system keychain or keystore.
- State the oldest system version supported.
