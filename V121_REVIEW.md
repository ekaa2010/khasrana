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

## Reference rebuild, phases 2-4
- Phase 2: room creation, open room filtering, code entry and lobby preserve the original native inputs, live room data, invitation and start routes.
- Phase 3: splash, sign-in, password recovery, account setup reuse isolated approved art; selected avatars/Google photos and account gate remain dynamic.
- Phase 4: account, friends, leaderboard and prizes use localized reference art (43 independent WebP components), proportional layouts and actual profile, friend/request, presence, ranking and achievement data. Guest/email linkage and user photo controls are retained; the cafe leaderboard repeats the actual top three rows under the podium while the other skins retain the original list. Awards preserve the existing requirements, unlock state, progress and exclusive rewards. The reference's five-online-match copy conflicts with the existing five-online-win award and was not substituted. The four initial prize cards follow the reference order; other awards remain scrollable.
- Reproduce with `CHROMIUM_PATH=/path/to/chromium python tests/reference-phase4-browser.py . ./reference-phase4-captures`. Fixtures explicitly avoid live network requests and WebSocket connections. Run all earlier reference browser suites and `node --test tests/v121-design-check.js`.
- 14/28 screens are included in the reference rebuild so far. Still a draft; no main merge, APK, website deployment, server, database or version change.

## Material and artwork quality pass across all 14 rebuilt screens
- Refined cafe-only copper, gold, emerald and deep brown materials, consistent rim highlights, selected states and progress strips. Removed the legacy white avatar overlay in the rebuilt cafe views. Improved isolated headings, portraits/podium, achievement artwork and corner ornament extraction (49 independent phase-4 assets), preserving the approved source colors. No full-screen image, global saturation filter, simulated live data, native event handler or game logic change.
- Final offline rerun: phase 1 (27), phase 2 (29), phase 3 (33), phase 4 (57): 146 browser checks passed without page errors; 7 static Node checks passed. Reviewed captures of all 14 views. Real data and remaining layout differences mean they are not pixel-identical to the reference.
- 14/28 reference screens rebuilt; this pass polishes those same 14 only. Approval still required before publication. No release, main, APK, website, server or database changes.

## Reference rebuild completed (28/28)
- Remaining 14: two- and four-player tables (plus three-player state), round summary, computer and online match results, reactions, chat, settings, match history, public player profile, tutorial, store, match menu and tournament. The default café skin uses localized materials and illustrations from the references (24 additional independent WebP assets); alternate app, table and card skins are preserved.
- Real interactive cards, seats, loss totals, forced/burned card states, scoring, navigation, settings and results are retained. The actual winner determines result messaging; computer result includes the entire accessible breakdown, and ranked online XP is not fabricated for CPU matches. Online chat and reactions use native controls. Genuine champion/friend state controls public profile badges; the player name and dynamic data remain DOM text.
- Store and 4/8/16-participant elimination bracket remain explicitly previews (no commerce, sign-up or live tournament backend); their profile controls are the actual home controls, not duplicates. Reference differences remain where needed for real game state, game hints, long names and existing choices.
- Offline QA: 146 earlier browser checks + 97 remaining-view browser checks + 8 static Node checks passed (251 checks total). All 33 capture states reproduced without uncaught page errors. Five phone/landscape viewports exercised at 320x568, 360x640, 414x808, 480x960 and 844x390.
- Reproduce: `CHROMIUM_PATH=/path/to/chromium python tests/reference-remaining-browser.py .`, `node --test tests/v121-design-check.js`, and `python tests/visual-capture.py . ./visual-captures`. Browser tests and screenshots use local synthetic fixtures and block external requests/WebSockets. No visual evidence is a pixel-match certification. Production authentication, real multiplayer and physical Android/WebView validation are still required.
- All 28 approved screen references are covered. Draft only: no main merge, service-worker/release bump, APK build, website deployment, server or database changes.

## v121 release preparation (signed APK pending)
- Source `APP_VERSION`, service-worker cache and Android source manifest now carry 121. **Do not merge yet:** `version.json` and the published v120 APK intentionally remain unchanged until a v121 APK is built and signed in the original Android build environment.
- The Android activity loads bundled `assets/www/index.html`. The original signing key is not stored in this repository and must stay in the original secure build environment. Do not generate a replacement key, disable verification or commit credentials.
- Build with the exact index.html from this branch, original application ID `com.ekaa2010.khasrana`, versionCode/name 121, same native code and original signing certificate. Run `python tests/prepare-release.py /path/to/signed-v121.apk --apksigner /path/to/apksigner --aapt2 /path/to/aapt2 --stage` to validate signature, package, version, embedded HTML and generate actual update size/SHA-256. Commit the verified APK and generated version.json in one release commit, then merge and verify published assets. Test installation over v120 and real gameplay/account flows before declaring the Android release verified.
