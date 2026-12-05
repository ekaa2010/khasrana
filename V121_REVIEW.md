# v121 design candidate (not released)

- Use individually extracted illustrations from the approved designs for the splash, sign-in, password reset and store. Keep existing approved café/trophy assets. Add account setup avatar and separate profile title/name rows.
- Tournament: single-elimination **preview** for 4/8/16 players, not registration or a live tournament engine. Store: coming-soon preview, no commerce.
- Offline checks: `node --test tests/v121-design-check.js` (inline JavaScript parsing, bracket geometry, asset and route wiring).
- Before release: visually review all 28 screens side-by-side at target mobile widths, including long names, alternative themes and Android WebView. Verify online and account flows against staging. Do not publish until approved.
- APK, service worker and release metadata stay at v120 intentionally. A new signed APK and synchronized release version must be prepared before publication.

## Visual calibration follow-up
- Home: extracted wordmark, larger aspect-ratio-preserving café artwork, compact championship card, sticky bottom navigation. Long-name/profile overlap assertions at 320×568, 360×640, 414×808, 480×960 and 844×390.
- Online: collapsible identity editor, reference-style headers, compact create form, live filtering of the loaded rooms by availability/name/code; a syntactically complete code does not claim server validation.
- Default emerald table: thin gold/wood rim, dark felt, existing seat positions and hitboxes retained. Computer two-player final shows score cards driven by totals, with full breakdown under details; online retains ranked XP and round table. Chat portraits use genuine seat data only.
- Reproduce screenshots with Python Playwright (isolated loopback server, all non-local requests and WebSockets blocked): `CHROMIUM_PATH=/path/to/chromium python tests/visual-capture.py . ./visual-captures`. Without CHROMIUM_PATH it uses Playwright's installed Chromium. All visible player/ranked data in captures is synthetic; it is not a live test. Some visual differences from the references remain. No claim of pixel matching or production readiness.
- Final illustration pass: the home and online overview now embed their individually isolated café scenes directly from their approved 898×1751 references; no screen capture is used for interactive controls. Other views keep the standalone café asset.

## Reference rebuild, phase 1 (home + online overview)
These two screens now use the approved 898×1751 composition as a proportional layout grid. Each of 31 independent, localized WebP component textures (button surfaces/static labels/icons/corners) was extracted from the original approved references; no complete screen is used as an interactive backdrop. The original HTML buttons and handlers are reused, including their semantic labels, focus/press states, notification badges and accessibility names. Dynamic player name/avatar/title/level/XP are always real DOM content. Names auto-fit; longer awards can wrap. On shorter phones the main content scrolls independently of the bottom nav. The expanded avatar editor remains ordinary live form flow. Other skins retain their original layout.

Offline commands:
- `node --test tests/v121-design-check.js`: syntax, bracket geometry, artwork integrity, unique semantic button controls.
- `CHROMIUM_PATH=/path/to/chromium python tests/reference-v2-browser.py . ./reference-v2-captures`: local browser click-through, 5 viewport geometries, edit/return and alternate-skin isolation. The rooms-list network request is stubbed deliberately; this tests navigation, not the live server.
- `python tests/visual-capture.py . ./visual-captures`: fixture screenshots of the extended app.

Only home and collapsed online overview were rebuilt in this phase. Other approved screens still need the same reference-driven treatment. This is a draft only; no release version, APK, main branch, production server or database changes.
