# Website readiness checklist

Scope: classroom/local Flask application. This revision does not publish the application or imply instructor approval. The dataset, filter and research methods remain the same as the previous AZMet build. The approval status and data redistribution checks are retained in academic documentation, not shown as interface banners.

| # | Checklist item | Implementation and verification |
|---|---|---|
| 1 | Privacy policy | `/privacy` describes account data, session cookies, optional analytics and operator contact process; template rendered. |
| 2 | Terms | `/terms` describes educational use, responsible access and limitations; template rendered. |
| 3 | API keys off front end | No external API key needed; secret stays in environment or excluded local instance file. |
| 4 | Force HTTPS | HTTPS origin, redirect, HSTS, secure cookies and optional trusted-proxy config implemented; live TLS/deployment and Flask test pending. Local HTTP is retained deliberately. |
| 5 | Cookie banner | Essential-only and optional analytics choices, CSRF POST and persistent preference; runtime test pending. |
| 6 | Meta title and description | Page titles, description and public canonical URLs when configured. |
| 7 | Social preview image | Optimized local 1200×630 JPEG with Open Graph tags; real social crawler verification requires deployment. |
| 8 | Favicon | Local SVG favicon and theme color. |
| 9 | Sitemap and robots.txt | Dynamic public sitemap; protected routes excluded; Flask route test pending. robots.txt is not an access-control mechanism. |
| 10 | Alt text | Descriptive graph text and labeled animation iframes; decorative CSS art hidden where appropriate. |
| 11 | Compress images | Lossless PNG optimization and optimized social JPEG; chart data unchanged. |
| 12 | Load speed | Lazy graph and iframe loading, public static caching, no external fonts or analytics scripts; actual server performance benchmark pending. |
| 13 | Color contrast | Darkened muted text, visible focus indicators and underlined footer links; comprehensive WCAG audit pending. |
| 14 | Mobile testing | Chromium static template layout previews at 390px and 1440px for home, dashboard, privacy, terms and 404; no page-width overflow; mobile navigation toggle checked. Actual Flask and animation playback tests pending. |
| 15 | Custom 404 | Styled 404 template; route status test pending. |
| 16 | Broken links | Rendered template assets checked; AZMet source links verified; actual live routes still need Flask test. |
| 17 | Form validation | Existing Flask-WTF/CSRF and password confirmation retained; runtime account tests pending. |
| 18 | Spam protection | Bounded in-memory rate limiting on login and registration POSTs; tests supplied; production multi-worker shared limits recommended. |
| 19 | Analytics | Opt-in first-party aggregate daily public page counts; no third-party tracking; runtime and consent tests pending. |
| 20 | One call to action | Primary landing-page action is Explore dashboard; secondary methodology is a text link. |

## Local verification

1. Install the dependencies in the approved environment and run `python -m pytest -q`.
2. Run `python app.py` and open `http://127.0.0.1:5000`.
3. Test registration, login, logout, analysis regeneration and both Play/Pause animation controls.
4. Check Privacy, Terms, Cookie settings, `/robots.txt`, `/sitemap.xml` and a nonexistent URL.
5. Verify consent: use Essential only and confirm no counts are collected; allow analytics, visit public pages, then run `python analytics_report.py`. Return to Essential only and confirm counts do not increase.
6. Use browser mobile emulation at 390px; inspect navigation, forms, tables and playable animations. Inspect Network and Lighthouse on the running app.

## Test evidence

- Python compilation completed; eight pipeline tests passed, two Flask-related test modules skipped because Flask and its required extensions are unavailable in the execution environment.
- Seven Jinja templates rendered with preview context; static asset references verified. Five layouts checked at two viewport widths in Chromium using static HTML previews (not a running Flask server). Animations were not exercised during these layout tests.
- No real TLS deployment, browser end-to-end authentication test, production speed benchmark or public accessibility certification was performed.
