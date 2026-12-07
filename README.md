# AgriFlux Analytics | AGR-01

Flask application for analyzing daily reference evapotranspiration and meteorological conditions at Tucson, Arizona, from 2020 to 2024. Based on the Activity 10 Flask account model and route structure.

## Dataset

Arizona Meteorological Network (AZMet), University of Arizona Cooperative Extension. Station `az01`, January 1, 2020–December 31, 2024. Summer = June–August; winter = December–February. Other months remain in the overall analysis. The five original annual CSVs supplied for this project are preserved in `data/raw/annual/`. The merged file is `data/raw/azmet_daily.csv`.

- Download: https://www.azmet.arizona.edu/past-data
- Variables: https://www.azmet.arizona.edu/about/data-variables
- 1,827 records; 1,826 retained after complete-case cleaning. ETo is calculated by AZMet using Penman–Monteith, not measured crop water use.
- Publicly accessible data; explicit redistribution license not verified. Confirm permission before publishing data or data-derived files publicly. The dataset and filter still require instructor approval.

## Run on Windows

Open this directory in PowerShell. If starting fresh:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Open http://127.0.0.1:5000. Register a local account and sign in. Results are already bundled; use **Run analysis** to regenerate. The app creates an empty SQLite database and random local secret under `instance/` unless `AGRIFLUX_SECRET_KEY` is supplied. Never commit `instance/`, `.env`, or account records. If Windows Application Control blocks a dependency, consult the administrator or use an approved compatible environment; do not disable security controls.

## Reproduce the analysis

```powershell
.\.venv\Scripts\python.exe merge_data.py
.\.venv\Scripts\python.exe run_analysis.py
.\.venv\Scripts\python.exe -m pytest -q
```

The pipeline validates metric columns, filters station and date, removes duplicate records, excludes incomplete and invalid rows and conservatively excludes station review flags. IQR outliers are retained. Sample variance and SD use `ddof=1`. Pearson correlations and seasonal comparisons are descriptive; ETo depends on weather inputs, and daily observations can be autocorrelated.

## Files

- `app.py`, `models.py`, `forms.py`: Flask routes, accounts and validation.
- `analysis/`: preparation, statistics and visualization.
- `templates/`, `static/`: web interface.
- `outputs/`: graphs, playable HTML animations, numerical results.
- `documentation/`: data dictionary, proposal, analysis notes, tests and defense guide.

The self-contained Plotly animations use Play and Pause controls. Research files are served through authenticated routes. The cache is tied to the source CSV hash.

## Git and submission

Retain the original Activity 10 Git history by copying the project files into a local clone of your original repository. Review changes before committing. Use the repository name specified by the instructor. Confirm dataset redistribution rights before including data in a public repository. No remote repository has been published by this build. The instructor's approval, local browser/authentication tests, and final IEEE template and screenshots remain outstanding. Follow your course's rules on acknowledging software or AI assistance.

## Website readiness

Local use stays on HTTP at 127.0.0.1. For a real HTTPS deployment, configure TLS at the hosting server and set `AGRIFLUX_PUBLIC_ORIGIN` to the HTTPS origin (no trailing path). Set `AGRIFLUX_TRUST_PROXY=1` only behind a single trusted reverse proxy that replaces X-Forwarded-Proto and restricts direct access to the application. Use a production WSGI server, not Flask's development server. Verify HTTPS redirection, secure cookies, HSTS, host validation and deployment-specific security before opening access.

Optional first-party analytics are disabled by default; the consent banner allows essential-only or opt-in aggregate public page counts. Run `python analytics_report.py` to inspect local counts. No third-party scripts are used. Authentication rate limiting is in-memory, per connection address and endpoint (10 POST attempts in five minutes); a production multi-worker deployment needs shared rate limiting and appropriate proxy configuration. The policy pages are educational notices describing this implementation and should be reviewed for the actual deployment. See `documentation/LAUNCH_CHECKLIST.md`.
