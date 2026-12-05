# KHASRANA v122 — official default design and account-theme migration

## Defect reproduced against published v121
An upgrade fixture retained table t1, cards c1, and old account appTheme a1. Boot correctly derived café a21, but acctApplyProfile() reapplied the obsolete account appTheme after the table/card setters. This switched the entire interface back to the green legacy theme despite APP_VERSION being 121.

## Fix
- Derive app skin before first paint and after account restoration from the table/card pair: café a21 by default; deliberate complete alternative bundles retain their associated app skin.
- Make a21 the catalog fallback. Do not erase user preferences, accounts, achievements, or alternative designs. Do not force a remote settings rewrite.
- Add the official café as the first selectable full design in Settings, with its independently selectable default table/cards and accurate selected state. Players can choose an alternative and return to the official design with one tap.
- Keep the approved v121 artwork and game logic. No backend or database changes.

## Validation
- 251/251 prior browser/static regression checks rerun on this exact candidate; no JS page errors.
- 19/19 new migration/settings checks passed, including the legacy account reproduction, complete alternate bundles, mixed/invalid settings, and UI clicks selecting an alternative then returning to café.
- Reproduce: `CHROMIUM_PATH=/path/to/chromium python tests/v122-theme-migration.py . ./v122-theme-captures`; run the existing v121 suites too.
- Browser fixtures are local-only. Physical Android upgrade and real-account validation remain pending.

## Release gate
The source APP_VERSION, Android manifest and SW cache version are 122. The current production APK and update metadata remain 121; do not merge until a new APK is built in the original Muse Android signing environment. Use existing signing key, package, exact candidate index.html, versionCode/name 122, and run `python tests/prepare-release.py /path/to/signed-v122.apk --apksigner /path/to/apksigner --aapt2 /path/to/aapt2 --stage`. Commit the verified APK and regenerated version.json together, then push the candidate branch. Do not replace the signing key.
