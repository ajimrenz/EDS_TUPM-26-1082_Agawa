# Demonstration and defense preparation

Use actual approved data only. Before demonstration, complete the README setup, run all tests, verify output files and confirm the app is accessible locally.

## Demonstration sequence
1. Explain AGR-01, ETo as a reference water-loss estimate, and why agricultural scheduling benefits from understanding variation.
2. Open Home and show the animated Sign Up form. Test mismatching passwords and then register a new demo account.
3. Sign in with incorrect credentials once, then correct credentials. Explain hashing, CSRF and the protected dashboard.
4. State the verified dataset provider, approved filter, date period and actual sample size. Click Run analysis. Explain the conversion, duplicate, missing, QC and exclusion counts. Verify raw = outside filter + filtered, and filtered = duplicates + excluded + final.
5. Present descriptive results and summer/winter comparisons with actual sample sizes, units, and limitations.
6. Interpret the histogram, correlation heatmap and boxplot. Point out that unusual values are not automatically errors and correlation is not causation.
7. Play and pause each HTML animation; explain cumulative month frames versus monthly paired observations, fixed scales and missing-date gaps.
8. Open Dataset Explorer, search by date, navigate pages and download the cleaned data. Explain provenance and the source hash.
9. Sign out using the button, show animated confirmation and verify that reopening `/dashboard` or `/research/histogram` redirects to sign-in.
10. Connect actual outputs to the paper and show the source repository and measured processing time.

## Questions and suggested answers
1. What is ETo? Daily depth of evapotranspiration from a standardized reference surface, not actual crop ET.
2. Why this station? The Tucson AZMet station provides five complete calendar years of daily records; one ETo value is missing.
3. Why five years? To examine multiple seasonal cycles; 1,827 is the potential day count, not actual retained n.
4. Why summer/winter? They are conventional meteorological seasons in Arizona and provide a meaningful descriptive contrast.
5. What happens to spring/autumn? Included in full-period statistics, excluded from the two-group comparison.
6. What is your unique filter? Station az01 AND dates 2020-01-01 through 2024-12-31 inclusive, subject to approval.
7. Are all variables measured? Weather variables are observed; ETo is provider-derived.
8. Why no machine learning? The required task is descriptive analysis and visualization; prediction requires extra evaluation and is not claimed.
9. Why NumPy? It provides reproducible numerical array calculations for mean, median, variance and SD.
10. Why ddof=1? It uses the sample variance denominator n−1; results describe the retained sample and do not imply independent observations.
11. What is skewness? A measure of asymmetry; adjusted Fisher–Pearson skewness is reported when defined.
12. What is IQR? Q3−Q1; 1.5 IQR fences flag observations without automatically deleting them.
13. Why retain outliers? Valid extreme weather may be meaningful; statistical extremeness alone is not evidence of error.
14. What is Pearson r? A measure of linear association between two numerical variables; it is undefined for constant variables.
15. Why can ETo correlate with weather? Weather variables participate in the provider's ETo calculation, so mathematical dependence is expected; correlation is not causation.
16. Why complete cases? A common retained sample enables consistent comparisons; the drawback is possible selection bias and lost observations.
17. How are QC flags handled? The pipeline excludes records with nonzero, unknown or missing station review flags. No such records were found in the supplied subset.
18. Why Flask-Login? It manages authenticated sessions and route protection; it does not replace password hashing or CSRF.
19. Why hash passwords? The database stores a one-way password verifier, not plaintext.
20. Why POST logout? Logout changes session state, so a CSRF-protected POST prevents unwanted cross-site actions.
21. Why protect output routes? Public static files bypass authentication; research outputs are served through a login-required allowlist.
22. How is analysis reproduced? Preserve the raw data, explicit filter, methods, dependency versions and source hash; use Run analysis or the CLI.
23. How is processing time measured? `perf_counter` covers data loading through figure and numerical export creation; browser rendering is not included.
24. How do the animations differ? One accumulates a daily time series through months; the second displays each month's paired temperature–ETo observations.
25. Can this identify an optimal irrigation schedule? No; crop coefficients, soil water, rainfall, irrigation system and validation would be required.
