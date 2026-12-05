# v121 design candidate (not released)

- Use individually extracted illustrations from the approved designs for the splash, sign-in, password reset and store. Keep existing approved café/trophy assets. Add account setup avatar and separate profile title/name rows.
- Tournament: single-elimination **preview** for 4/8/16 players, not registration or a live tournament engine. Store: coming-soon preview, no commerce.
- Offline checks: `node --test tests/v121-design-check.js` (inline JavaScript parsing, bracket geometry, asset and route wiring).
- Before release: visually review all 28 screens side-by-side at target mobile widths, including long names, alternative themes and Android WebView. Verify online and account flows against staging. Do not publish until approved.
- APK, service worker and release metadata stay at v120 intentionally. A new signed APK and synchronized release version must be prepared before publication.
