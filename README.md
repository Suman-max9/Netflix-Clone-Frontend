# Netflix landing page · Educational clone

An independent frontend exercise built with HTML, CSS and JavaScript. This project is unaffiliated with Netflix. The branding, imagery and clips belong to their respective owners. Prices and contact details are sample content.

## Open the demo

Open [index.html](index.html) in a browser. Keep the `assets` folder alongside it. No build, server or internet connection is needed to render the page. Images, video clips and Poppins fonts are bundled locally.

Sign In, Get Started and external footer links require a connection. Get Started validates the email locally and opens Netflix signup without forwarding the address. This demo has no accounts, backend or streaming service.

## Try it

- Switch between English and Hindi. Under Cookie Preferences, enable language storage to keep the selection on this browser. Disabling it removes the saved language. The demo uses local storage and sets no cookies.
- Use Enter or Space on a FAQ question. Escape dismisses the preferences dialog without saving.
- Enable reduced motion in your system settings to pause decorative clips. Browsers reporting a preference for more contrast get darker buttons and FAQ backgrounds, brighter placeholder text and stronger focus outlines.
- Hover over a TV or tab to its playback button to pause or resume a clip with Enter or Space. The control stays visible on touchscreens.

## Maintain the page

English copy lives in [index.html](index.html). Give each translatable text element a stable `data-i18n` key and add its Hindi translation in [preferences.js](preferences.js). Editing English text no longer breaks the lookup. Keep nested markup outside translated elements.

[style1.css](style1.css) contains the responsive layouts, accessibility overrides and local font declarations. The [Poppins license](assets/fonts/poppins-OFL.txt) is included.

## Run regression tests

Use Python 3.10 or newer. Initial setup downloads Playwright and its browser builds.

```sh
python -m pip install playwright==1.66.1
python -m playwright install chromium firefox
python tests/review.py
```

To use installed Google Chrome and Microsoft Edge alongside Playwright Firefox, run

```sh
python tests/review.py chrome firefox msedge
```

The suite opens a temporary browser profile offline. It checks local assets, video playback, reduced motion, contrast preference, footer destinations, translation coverage, horizontal overflow at six widths, keyboard FAQ controls, preference storage and email validation. It does not submit forms, test external services or certify accessibility compliance.

## Accessibility checks

With Playwright and Chrome installed, run the following from the project root. The temporary npm package is only used by the test.

```sh
npm install --no-save --no-package-lock --ignore-scripts axe-core@4.10.3
python tests/accessibility.py
```

The audit runs offline in English and Hindi at 320 and 1440 pixels with FAQs closed, FAQs open and the preferences dialog open. It checks dialog focus and reports axe findings separately from items needing review. Additional contrast checks use computed colors and a pure white image under the hero overlay to test the brightest possible backdrop. For a separate screen reader check, navigate by heading, change languages, expand each FAQ and confirm that closing the dialog returns focus to Cookie Preferences.
