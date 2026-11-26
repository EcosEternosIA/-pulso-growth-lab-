# Quality assurance record

**Verified locally at the time this project was authored:**

- `python -m unittest discover -s tests -v`: **59 tests passed** (pure statistics, data provenance, parsing, risk rules, HTTP integration, CSV import, audit and access flags).
- `node --check public/assets/app.js` and `node --check public/assets/landing.js`: passed syntax validation (Node v22).
- `python -m compileall -q backend scripts tests`: passed.
- Browser render tests using headless Chromium/Playwright: no JavaScript page exceptions, responsive dashboard, A/B table, creative studio, three localization cards, mobile width and PT-BR landing page.
- Mobile layout was checked for horizontal overflow and corrected.
- Static fixtures generated directly from the same metric functions as the local API.

**Caveat:** Browser visual renders were isolated/mocked due to sandbox network restrictions. The API was tested separately through actual localhost HTTP requests. These checks do not substitute for a full end-to-end browser run on the eventual public URL.

### Future QA

- Cross-browser: WebKit and Firefox, actual screen reader manual audit, touch interactions and contrast audit.
- Production auth and permissions; live connectors; rate limiting; real integration contract tests.
- Localization review by native readers and legal counsel.
- Commercial campaign attribution validation.
