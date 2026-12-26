---
name: locale-ready
description: >
  Audits and fixes the internationalization of a web or Python project. A
  bundled scanner compares locale files for missing keys, extra keys, missing
  files, mismatched placeholders and empty values, and lists hardcoded UI text
  with file and line. The skill then moves text into translation keys with the
  library of the project and sets up plurals, locale-aware formatting and
  right-to-left layout.
license: MIT
metadata:
  author: KilimcininKorOglu
  version: "1.0.0"
  category: web
argument-hint: "[scan | fix] [path]"
---

# Internationalization and localization

Makes a project ready for more than one language, and checks that the languages it already has stay in step. `scan` is the default mode and changes nothing. `fix` moves hardcoded text into translation keys and repairs locale files. The optional path defaults to the current directory.

| Term          | Meaning                                                                                                        |
|---------------|----------------------------------------------------------------------------------------------------------------|
| i18n          | Preparing the code so text, dates, numbers and layout can change per language                                  |
| L10n          | The translations and the regional data for one locale                                                          |
| Locale        | A BCP 47 tag: language, with an optional script and region (`en`, `tr-TR`, `zh-Hans-CN`)                       |
| Base language | The language every other language is compared with. The scanner uses `en`, or the language named with `--base` |

Rules for this skill:

- Report only what the scanner or a command measured. Name the file and line.
- Never invent a translation. New keys go into the base language. Other languages receive a translation only from the user or from an existing source, and every missing key is listed in the report.
- A project with one language and no plan for a second needs no i18n. Say that and stop.

## Phase 1: Inspect the project

1. Find the library in use: look for `react-i18next`, `next-intl`, `vue-i18n`, `svelte-i18n`, `react-intl` in `package.json`, or `gettext` and `babel` in the Python dependencies.
2. Find where locale files live and how they are laid out: `locales/<lang>/<namespace>.json` or `locales/<lang>.json`.
3. Find how the active locale is chosen (URL segment, cookie, `Accept-Language` header) and where it is stored.
4. If the project has no library, pick the one that matches the framework and ask the user to confirm the choice before you add a dependency.

## Phase 2: Scan

The script path is relative to the directory that holds this `SKILL.md`, not to the current directory. Run the script with its absolute path.

```bash
python3 scripts/locale-ready.scan.py <path> [--base <lang>] [--max-text <n>]
```

Exit code `0` means no findings, `1` means findings, `2` means a file could not be read or the path is wrong. The first output line states how many locale files and UI source files were checked. Copy that line into the report.

The scanner reports three groups:

| Group             | What it holds                                                                                                                                                       |
|-------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| READ ERRORS       | A locale file that is not valid JSON or is not an object, or a source file that is not UTF-8. Fix these first, because the files are skipped                        |
| LOCALE FILES      | Per language and namespace: files missing, keys missing, keys not in the base, keys whose placeholders differ from the base, keys that are empty                    |
| HARDCODED UI TEXT | Candidates only: text between tags and in `title`, `placeholder`, `alt`, `aria-label` and `label` attributes of `.tsx`, `.jsx`, `.vue`, `.svelte` and `.html` files |

Read the text candidates yourself and sort each one. Translate visible text. Leave out a brand name, a code sample, and text that is only a symbol. The scanner skips test and story files, and it skips `node_modules`, `dist`, `build` and similar directories.

What the scanner does not cover, so check it by hand when the project needs it:

- Strings in script code, such as `toast("Saved")`, `alert(...)`, validation messages and ternaries (`ok ? "Yes" : "No"`). Search for them with `rg`.
- Messages produced on the server, for example API error text and e-mail templates.
- `.po`, `.xliff`, YAML and other locale formats. Only JSON locale files are compared.
- Whether a key used in code exists in the locale files. Run the project's own i18n extraction tool for that.

## Phase 3: Fix (mode `fix`)

Run the scan first and keep its output. Then, for each approved candidate:

1. Choose a key. Keys are stable and describe the role of the text, grouped by feature: `checkout.pay_button`. Do not use the English sentence as the key, and never reuse one key for two meanings.
2. Add the key and the text to the base language file. Put it in the namespace of the feature.
3. Replace the text in the source with the translation call of the library.
4. Pass variables to the message. Never join translated pieces with `+` or a template string, because word order differs between languages.
5. Use the plural syntax of the library for every message that holds a count.
6. For text with markup inside, use the rich-text feature of the library (`Trans` in react-i18next, `t.rich` in next-intl), not several joined keys.

For a placeholder mismatch, make the translated message use the same variable names as the base message. For an invalid locale file, repair the syntax and keep every key.

After the edits, run the scanner again, run the type check or build of the project, and show the findings before and after. List the keys that still need a translation, grouped by language.

## Patterns

### react-i18next

```tsx
import { useTranslation } from 'react-i18next';

export function Inbox({ count }: { count: number }) {
  const { t } = useTranslation('inbox');
  return <p>{t('unread', { count })}</p>;
}
```

```json
{
  "unread_one": "You have {{count}} unread message",
  "unread_other": "You have {{count}} unread messages"
}
```

i18next picks the plural key from the `count` option and the plural rules of the active language. A language with more plural forms needs more suffixed keys.

### next-intl

```tsx
import { useTranslations } from 'next-intl';

export default function Followers({ count }: { count: number }) {
  const t = useTranslations('Profile');
  return <p>{t('followers', { count })}</p>;
}
```

```json
{
  "Profile": {
    "followers": "{count, plural, =0 {No followers yet} =1 {One follower} other {# followers}}"
  }
}
```

`#` prints the count in the number format of the locale.

### Python gettext

```python
import gettext

translation = gettext.translation("messages", localedir="locales", languages=["tr"], fallback=True)
_ = translation.gettext
ngettext = translation.ngettext

print(_("Welcome to the app"))
print(ngettext("%(n)d file", "%(n)d files", 3) % {"n": 3})
```

Plain `from gettext import gettext as _` returns the source text when no catalog is installed, so a call can look correct while nothing is translated. Without `fallback=True`, `gettext.translation` raises `FileNotFoundError` when the catalog is missing. Choose on purpose: fail at start-up in production, and use the fallback in tests.

## Formatting

Never format dates, numbers, currencies or lists by hand. Use `Intl` in JavaScript and the locale data of the library in Python.

```js
new Intl.DateTimeFormat("tr-TR", { dateStyle: "long" }).format(date);   // 5 Ocak 2026
new Intl.NumberFormat("de-DE", { style: "currency", currency: "EUR" }).format(1234.5); // 1.234,50 €
new Intl.RelativeTimeFormat("tr", { numeric: "auto" }).format(-1, "day"); // dün
new Intl.PluralRules("ar").resolvedOptions().pluralCategories; // zero, one, two, few, many, other
```

Plural forms differ per language. English and Turkish use `one` and `other`. Arabic uses six forms. Japanese uses only `other`. A translator must write as many forms as the target language needs, so never assume two forms.

Case conversion is also locale-specific. In Turkish the uppercase of `i` is `İ`, and the default conversion gives `I`:

```js
"i".toLocaleUpperCase("tr"); // İ
"I".toLocaleLowerCase("tr"); // ı
```

Pass the locale whenever you change the case of text the user reads or sorts.

## Right-to-left languages

- Set `lang` and `dir` on the `<html>` element from the active locale: `<html lang="ar" dir="rtl">`.
- Write layout with logical CSS properties: `margin-inline-start`, `padding-inline-end`, `inset-inline-start`, `text-align: start`. Physical `left` and `right` do not follow the direction.
- Mirror only icons that show a direction, such as arrows, chevrons and back buttons. Do not mirror logos, clocks or images that carry text.
- Mark user-written text of unknown direction with `dir="auto"` or `<bdi>`, so a name in another script does not reorder the sentence around it.
- Keep phone numbers, code and URLs left to right inside a right-to-left sentence.

## Locale choice and fallback

- Store the chosen locale in a cookie, so the server renders the right language on the first response. A value kept only in the browser storage reaches the server too late.
- Define one fallback chain, for example `tr-TR` then `tr` then `en`.
- When a key is missing, show the fallback text and log the key. Make tests fail on a missing key in the base language.
- Text length changes between languages and can break a fixed-size layout. Test with a long pseudo-translation and with a right-to-left language before release.

## Report

State the scanner header line, the findings before and after, the files you changed, and the keys that still need a translation per language. End with the areas you did not check and why, for example "server-side messages" or "`.po` files".
