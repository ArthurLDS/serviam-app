# Serviam website localization

GitHub Pages continues to serve the repository root without a build step.
The localized HTML is generated and committed. To update the landing page:

1. Edit `i18n/source.html` (Brazilian Portuguese source).
2. Keep the numbered translation rows in the TSV files aligned with the visible text/attribute runs in the source.
   `python3 i18n/build.py --list-source`.
3. Run `python3 i18n/build.py`, then review both the translations and generated pages.

The root page renders in English. Its only automatic language switch uses the browser’s ordered preferences, leaving English if no language matches. Direct language links always win. The English link adds `?lang=en` to opt out of auto-detection. All screenshots and existing app store destinations are shared across versions.

Appearance settings are shared across locales and stored only in the browser. Run `node i18n/test-theme.cjs` to verify selection and persistence.
