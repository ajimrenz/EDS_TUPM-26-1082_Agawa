# Dataset verification proposal — AGR-01

**Proposed title:** AgriFlux Analytics: A Flask-Based Analysis of Reference Evapotranspiration and Meteorological Conditions in Tucson, Arizona (2020–2024)

**Provider:** Arizona Meteorological Network, University of Arizona Cooperative Extension. Source: https://www.azmet.arizona.edu/past-data. Data dictionary: https://www.azmet.arizona.edu/about/data-variables. Public access confirmed; explicit redistribution license not verified. Instructor approval and confirmation of unique subset remain pending.

**Filter:** meta_station_id = az01; datetime between 2020-01-01 and 2024-12-31 inclusive. Five original daily CSVs, 1,827 records. Complete-case subset contains 1,826. See DATA_DICTIONARY.md for actual headers and units. Comparison groups: summer (June–August, n=460) and winter (December–February, n=451).

**Research question:** How does daily reference evapotranspiration vary across the selected years and seasons, and how is it associated with temperature, humidity, solar radiation and wind speed?

**Methods:** Sample descriptive statistics, adjusted skewness, IQR outlier assessment, Pearson correlation and descriptive seasonal comparison. Preserve statistical extremes and exclude only incomplete or invalid records and station review flags according to the documented rule.

**Visualizations:** ETo histogram, correlation heatmap, seasonal ETo boxplot, cumulative chronological daily ETo animation, and monthly temperature–ETo scatter animation.

**Limitations:** ETo is provider-derived, not directly measured crop water use. Associations may reflect mathematical dependence on input variables and seasonal autocorrelation. Single-station observations cannot establish causal effects or crop-specific irrigation requirements.

Instructor decision: ____________________ Date: __________
