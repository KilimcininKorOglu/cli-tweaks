---
name: ascelerate
description: >
  Drives App Store Connect through the ascelerate command line tool: app
  versions, builds, metadata localizations, screenshots and previews, review
  submission, in-app purchases, subscriptions, in-app events, custom product
  pages, customer review replies and provisioning. It reads the tool's own help
  before each command, separates read-only commands from commands that change
  the live account, and asks the user before every write that is public or
  cannot be undone.
license: MIT
metadata:
  author: KilimcininKorOglu
  version: "1.0.0"
  category: ios
argument-hint: "<task in App Store Connect>"
disable-model-invocation: true
---

# ascelerate

`ascelerate` is a Swift command line tool for the App Store Connect API. Every command talks to the live account of the user. Use it instead of the web interface for the tasks below.

## Rules

- Read `ascelerate <group> <command> --help` before the first use of a command in a task. The tool changes between releases, and `ascelerate version` names the installed one. A flag in this file that the help does not list is wrong: follow the help.
- Read-only commands may run without asking: `list`, `info`, `view`, `versions`, `groups`, `show`, `tiers`, `status`, `preflight`, `export`, `download`, `view-codes`, `doctor`, `rate-limit`, `version` and `--help`. Every other command writes to the account. Ask the user before it, and name the command in the question.
- These writes are public or cannot be undone. Ask before each one, and treat an approval as covering only that one command:
  - `apps review submit`, `apps review cancel-submission`, `iap submit`, `sub submit`, `sub submit-group`
  - every `delete`, `delete-group`, `delete-response` and `remove`
  - `certs revoke` and `profiles reissue`
  - `reviews respond`
  - `iap pricing set`, `iap pricing override`, `sub pricing set` and `sub promo-offer` or `offer-code` changes
  - `apps availability`, `apps phased-release` and `apps media upload --replace`
  - `builds upload`
  - `run-workflow`, especially with `--yes`
- Add `-y` or `--yes` only after the user approved that exact command. The flag removes the tool's own confirmation prompt.
- A command run without its arguments opens an interactive picker. Pickers need a terminal, so always pass every argument explicitly.
- Credentials are the user's own step: `ascelerate configure` asks for an API key ID, an issuer ID and the `.p8` private key file. Do not read, print or copy the key file. Do not pass a secret on the command line: leave `--demo-account-password` to the user.
- Do not run `ascelerate install-skill`. It installs the upstream skill file for the installed agents and replaces this one.
- Use `<version>` and `<bundle-id>` placeholders. Take real values from `apps info` and `apps versions`.

## Detect

```bash
ascelerate version
ascelerate apps list
ascelerate alias list
ascelerate rate-limit
```

`apps list` and `rate-limit` need credentials. When they fail with a credentials error, report it and stop: configuring credentials is the user's step. The API allows 3600 requests per rolling hour, and `rate-limit` shows the usage.

## Bundle IDs and aliases

Every app command takes a bundle ID. A short alias works in its place: any argument without a dot is looked up as an alias, and a real bundle ID always contains a dot. Aliases are stored in `~/.ascelerate/aliases.json`.

```bash
ascelerate alias add <name>
ascelerate alias list
ascelerate alias remove <name>
```

`alias add` without a name opens a picker. Names use letters, digits, dash and underscore.

## Versions and builds

```bash
ascelerate apps versions <bundle-id>
ascelerate apps create-version <bundle-id> <version> --platform ios
ascelerate apps build attach-latest <bundle-id>
ascelerate apps build attach <bundle-id>
ascelerate apps build detach <bundle-id>
ascelerate builds list --bundle-id <bundle-id>
ascelerate builds archive --scheme <scheme>
ascelerate builds validate --latest --bundle-id <bundle-id>
ascelerate builds upload --latest --bundle-id <bundle-id>
ascelerate builds await-processing <bundle-id>
```

- `--version <version>` targets one version. Without it the commands use the latest editable version, which is the version in "Prepare for Submission" or "Waiting for Review".
- `builds archive`, `builds validate` and `builds upload` run `xcodebuild` and `xcrun altool` on this Mac. `builds archive` finds the project or workspace when one exists. `builds upload` and `builds validate` take a `.ipa`, `.pkg` or `.xcarchive` file, or `--latest` for the newest archive of one bundle ID.
- `builds await-processing` polls until the build leaves processing. It has `--interval` and `--timeout`: set both.

## Localizations

Two layers hold the text. Version localizations hold description, what's new, keywords, promotional text and the two URLs. App info localizations hold name, subtitle and the privacy URLs.

```bash
ascelerate apps localizations view <bundle-id>
ascelerate apps localizations update <bundle-id> --locale <locale> --whats-new "<text>"
ascelerate apps localizations export <bundle-id> --output localizations.json
ascelerate apps localizations import <bundle-id> --file localizations.json
ascelerate apps app-info view <bundle-id>
ascelerate apps app-info update <bundle-id> --locale <locale> --name "<name>" --subtitle "<subtitle>"
ascelerate apps app-info export <bundle-id> --output app-infos.json
ascelerate apps app-info import <bundle-id> --file app-infos.json
ascelerate apps app-info view --list-categories
```

The version localization file maps each locale to its fields. Only the fields present in the file change. Omitted fields stay as they are.

```json
{
  "en-US": {
    "description": "My app description.\n\nSecond paragraph.",
    "whatsNew": "- Bug fixes",
    "keywords": "productivity,tools,utility",
    "promotionalText": "Try our new features!",
    "marketingURL": "https://example.com",
    "supportURL": "https://example.com/support"
  },
  "de-DE": {
    "whatsNew": "- Fehlerbehebungen"
  }
}
```

The app info file has no documented field list. Run `app-info export` to get the real shape, edit that file and import it again.

Age rating uses the field names of the API. Intensity fields take `NONE`, `INFREQUENT_OR_MILD` or `FREQUENT_OR_INTENSE`, and boolean fields take `true` or `false`:

```bash
ascelerate apps app-info age-rating view <bundle-id>
ascelerate apps app-info age-rating export <bundle-id> --output age-rating.json
ascelerate apps app-info age-rating import <bundle-id> --file age-rating.json
```

## Screenshots and previews

```bash
ascelerate apps media download <bundle-id> --folder media
ascelerate apps media upload <bundle-id> media
ascelerate apps media upload <bundle-id> media --replace
ascelerate apps media verify <bundle-id>
```

The media folder has a locale folder, then a display type folder, then the files:

```
media/
├── en-US/
│   ├── APP_IPHONE_67/
│   │   ├── 01_home.png
│   │   └── 02_settings.png
│   └── APP_IPAD_PRO_3GEN_129/
│       └── 01_home.png
└── de-DE/
    └── APP_IPHONE_67/
        └── 01_home.png
```

- `APP_IPHONE_67` is required for an iPhone app and `APP_IPAD_PRO_3GEN_129` for an iPad app. The other display types are optional.
- `.png`, `.jpg` and `.jpeg` files become screenshots. `.mp4` and `.mov` files become app previews. The tool uploads files in alphabetical order, so number the names.
- `--replace` deletes the existing media in the matching sets before the upload. Ask first.
- Run `apps media verify` after an upload. It reports items that did not finish processing. Give it the folder to retry stuck items.

## Screenshot capture from simulators

The `screenshot` group captures App Store screenshots with UI tests in simulators.

```bash
ascelerate screenshot init
ascelerate screenshot create-helper
ascelerate screenshot doctor
ascelerate screenshot run
ascelerate screenshot run --languages en-US,de-DE
ascelerate screenshot frame
```

`init` writes `ascelerate/screenshot.yml` and `ascelerate/ScreenshotHelper.swift`. Add the helper to the UI test target, then call it from the tests:

```swift
override func setUp() {
    setupScreenshots(app)
    app.launch()
}

func testScreenshots() {
    screenshot("01-home")
    app.buttons["Settings"].tap()
    screenshot("02-settings")
}
```

The configuration keys, with the simulator names taken from `xcrun simctl list devices available`:

```yaml
project: MyApp.xcodeproj          # or workspace: MyApp.xcworkspace
scheme: AppUITests
devices:
  - simulator: <iPhone simulator name>
    # frameDevice: true
    # deviceBezel: ./bezels/<bezel>.png
  - simulator: <iPad simulator name>
languages:
  - en-US
  - de-DE
outputDirectory: ./screenshots
# framedOutputDirectory: ./screenshots/framed
clearPreviousScreenshots: true
eraseSimulator: false
localizeSimulator: true
overrideStatusBar: true
# darkMode: false
# disableAnimations: false
# waitAfterBoot: 0
# configuration: Debug
# testplan: <test plan>
# numberOfRetries: 0
# stopAfterFirstError: false
# reinstallApp: <bundle-id>
# xcargs: <extra xcodebuild arguments>
```

Run `screenshot doctor` after any change. It checks the configuration, the simulators, the bezels and the environment, and a key that the installed release does not know shows up there. Output goes to `screenshots/<language>/<device>-<name>.png`. Device bezels come from the Apple Design Resources; framing needs `frameDevice` and a `deviceBezel` path per device.

## Review submission

```bash
ascelerate apps review preflight <bundle-id>
ascelerate apps review info <bundle-id>
ascelerate apps review status <bundle-id>
ascelerate apps review submit <bundle-id> --platform ios
ascelerate apps review resolve-issues <bundle-id>
ascelerate apps review cancel-submission <bundle-id>
ascelerate apps review attachment list <bundle-id>
```

1. Run `preflight` first. It checks the build, the localizations, the app info and the media across all locales, and it exits non-zero when a check fails. Fix every failure before `submit`.
2. `apps review info` with no update flag prints the App Review contact, demo account and notes. With a flag it updates that field. Contact and demo account details are personal data of the user: ask for them, and never invent them.
3. `submit` offers to include in-app purchases and subscriptions that wait for review. Answer that prompt only as the user decided.
4. On an app that ships on more than one platform, pass `--platform`.
5. `resolve-issues` marks the issues of a rejection as resolved. Run it after the fixes, then submit again.

## App configuration

```bash
ascelerate apps availability <bundle-id>
ascelerate apps availability <bundle-id> --add <territory> --remove <territory>
ascelerate apps encryption <bundle-id>
ascelerate apps eula <bundle-id> --file eula.txt
ascelerate apps phased-release <bundle-id>
ascelerate apps phased-release <bundle-id> --enable
ascelerate apps subscription-grace-period <bundle-id>
ascelerate apps routing-coverage <bundle-id>
```

Without a change flag each of these prints the current state. Run that form first and show it to the user before a change.

## In-app purchases

```bash
ascelerate iap list <bundle-id>
ascelerate iap info <bundle-id> <product-id>
ascelerate iap create <bundle-id> --name "<name>" --product-id <product-id> --type CONSUMABLE
ascelerate iap update <bundle-id> <product-id> --name "<name>"
ascelerate iap submit <bundle-id> <product-id>
ascelerate iap delete <bundle-id> <product-id>
ascelerate iap localizations view <bundle-id> <product-id>
ascelerate iap localizations export <bundle-id> <product-id> --output iap.json
ascelerate iap localizations import <bundle-id> <product-id> --file iap.json
ascelerate iap pricing show <bundle-id> <product-id>
ascelerate iap pricing tiers <bundle-id> <product-id> --territory <territory>
ascelerate iap pricing set <bundle-id> <product-id> --price <price>
ascelerate iap pricing override <bundle-id> <product-id> --price <price> --territory <territory>
ascelerate iap availability <bundle-id> <product-id>
ascelerate iap offer-code list <bundle-id> <product-id>
ascelerate iap promoted list <bundle-id>
ascelerate iap images list <bundle-id> <product-id>
ascelerate iap review-screenshot view <bundle-id> <product-id>
```

The types are `CONSUMABLE`, `NON_CONSUMABLE` and `NON_RENEWING_SUBSCRIPTION`. `iap offer-code create` and `iap offer-code gen-codes` have required flags: read their help before use.

## Subscriptions

A subscription lives in a subscription group. `sub create` has no group flag: read `sub create --help` to see how the tool picks the group, and create the group first with `sub create-group`.

```bash
ascelerate sub groups <bundle-id>
ascelerate sub list <bundle-id>
ascelerate sub info <bundle-id> <product-id>
ascelerate sub create-group <bundle-id> --name "<name>"
ascelerate sub create <bundle-id> --name "<name>" --product-id <product-id> --period ONE_MONTH --group-level 1
ascelerate sub update <bundle-id> <product-id> --name "<name>"
ascelerate sub submit <bundle-id> <product-id>
ascelerate sub submit-group <bundle-id>
ascelerate sub delete <bundle-id> <product-id>
ascelerate sub delete-group <bundle-id>
ascelerate sub localizations export <bundle-id> <product-id> --output sub.json
ascelerate sub localizations import <bundle-id> <product-id> --file sub.json
ascelerate sub group-localizations export <bundle-id> --output group.json
ascelerate sub group-localizations import <bundle-id> --file group.json
ascelerate sub pricing show <bundle-id> <product-id>
ascelerate sub pricing tiers <bundle-id> <product-id> --territory <territory>
ascelerate sub pricing set <bundle-id> <product-id> --price <price> --territory <territory>
ascelerate sub intro-offer list <bundle-id> <product-id>
ascelerate sub offer-code list <bundle-id> <product-id>
ascelerate sub promo-offer list <bundle-id> <product-id>
```

The periods are `ONE_WEEK`, `ONE_MONTH`, `TWO_MONTHS`, `THREE_MONTHS`, `SIX_MONTHS` and `ONE_YEAR`. `--group-level 1` is the highest priority in the group. Offers (`intro-offer`, `offer-code`, `promo-offer`) have many required flags: read each help before use.

## Events, product pages and customer reviews

```bash
ascelerate events list <bundle-id>
ascelerate events create <bundle-id> --reference-name "<name>" --badge LIVE_EVENT --event-start <yyyy-MM-dd>
ascelerate events localizations export <bundle-id> <event> --output event.json
ascelerate product-pages list <bundle-id>
ascelerate product-pages create <bundle-id> --name "<name>" --locale <locale>
ascelerate reviews list <bundle-id> --unanswered --limit 50
ascelerate reviews info <review-id>
ascelerate reviews respond <review-id> --body "<reply>"
ascelerate reviews delete-response <review-id>
```

- `reviews respond` publishes a reply under the user's developer name and replaces an earlier reply. Show the reply text to the user and wait for the approval.
- `events` and `product-pages` also have `localizations` and `media` groups with the same `view`, `export` and `import` or `upload` pattern as above.

## Provisioning

```bash
ascelerate bundle-ids list
ascelerate bundle-ids register --name "<name>" --identifier <bundle-id> --platform IOS
ascelerate bundle-ids enable-capability <bundle-id> --type PUSH_NOTIFICATIONS
ascelerate devices list
ascelerate devices register --name "<name>" --udid <udid> --platform IOS
ascelerate certs list
ascelerate certs create --type DISTRIBUTION --output <directory>
ascelerate certs revoke <serial-number>
ascelerate profiles list
ascelerate profiles create --name "<name>" --type IOS_APP_STORE --bundle-id <bundle-id> --certificates <serial-number>
ascelerate profiles download "<name>" --output <directory>
ascelerate profiles reissue --all-invalid
```

- Run each command without arguments only in a terminal that the user watches: the interactive form asks for every value. With `--yes` the interactive mode is off, so pass every required argument.
- `certs create` writes a private key and a certificate to the output directory. Never delete credential or key files, and never print them.
- `certs revoke` breaks every build and profile that uses the certificate. Ask first, and name the certificate.

## Workflow files

A workflow file runs several commands in order. It has one command per line, without the `ascelerate` prefix. A line that starts with `#` is a comment, and blank lines are ignored. Quotes group an argument with spaces. The tool parses every step before it runs the first one, and a failing step stops the workflow.

```
# release.workflow
apps create-version <bundle-id> <version>
builds archive --scheme <scheme>
builds validate --latest --bundle-id <bundle-id>
builds upload --latest --bundle-id <bundle-id>
builds await-processing <bundle-id>
apps localizations import <bundle-id> --file localizations.json
apps build attach-latest <bundle-id>
apps review preflight <bundle-id>
apps review submit <bundle-id>
```

```bash
ascelerate run-workflow release.workflow
```

A workflow with `apps review submit` or `builds upload` is a write. List the steps to the user and ask before the run. Without `--yes` the tool confirms before it starts and prompts at the usual points. Do not add `--yes` unless the user approved the whole workflow, because it skips every prompt, the submission prompt included.

## Add a language to an app

Translate every item that holds user-facing text:

1. App info localizations: name, subtitle, privacy URLs. Always.
2. Version localizations: description, what's new, keywords, promotional text. Always.
3. In-app purchases, subscription groups and subscriptions. Ask the user which of them to translate.

Steps:

1. Export the source text:

   ```bash
   ascelerate apps app-info export <bundle-id> --output app-infos.json
   ascelerate apps localizations export <bundle-id> --output localizations.json
   ascelerate iap localizations export <bundle-id> <product-id> --output iap.json
   ascelerate sub group-localizations export <bundle-id> --output group.json
   ascelerate sub localizations export <bundle-id> <product-id> --output sub.json
   ```

2. Ask the user which products to translate.
3. Translate the exported text into the new locale and add the locale to each file. Keep the length limits of the store fields.
4. Show the translated files to the user. Import them only after the approval: each `import` writes to the live account, and the tool offers to create the missing locale.

   ```bash
   ascelerate apps app-info import <bundle-id> --file app-infos.json
   ascelerate apps localizations import <bundle-id> --file localizations.json
   ascelerate iap localizations import <bundle-id> <product-id> --file iap.json
   ascelerate sub group-localizations import <bundle-id> --file group.json
   ascelerate sub localizations import <bundle-id> <product-id> --file sub.json
   ```

## Report

End each task with the commands you ran, the commands that changed the account with the user's approval for each, and the commands you did not run and why. Newer releases of the tool add flags that this file does not list, for example `--json` output and `--dry-run`: check `--help` for them.
