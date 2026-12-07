# Research results — provisional until dataset approval

## Coverage and cleaning

The five supplied AZMet Tucson annual files cover 1,827 consecutive daily dates. One missing ETo value (February 18, 2020) was excluded, leaving 1,826 complete records. No duplicate dates, invalid physical values or flagged station review records were found. No interpolation was used.

## Descriptive statistics

| Variable | Mean | Median | Sample SD | Sample variance | IQR | Skewness | IQR flags |
|---|---:|---:|---:|---:|---:|---:|---:|
| ETo (mm/day) | 4.681 | 4.700 | 2.225 | 4.949 | 4.000 | 0.104 | 0 |
| Temperature (°C) | 21.017 | 21.650 | 8.629 | 74.463 | 15.575 | -0.088 | 0 |
| Relative humidity (%) | 38.577 | 36.000 | 17.707 | 313.523 | 27.000 | 0.597 | 2 |
| Solar radiation (MJ/m²/day) | 20.684 | 20.825 | 6.898 | 47.580 | 11.783 | -0.204 | 0 |
| Wind speed (m/s) | 1.558 | 1.400 | 0.646 | 0.417 | 0.800 | 1.187 | 54 |

Daily ETo ranged from 0.3 to 10.9 mm/day. The close mean and median and small positive skewness suggest a roughly balanced overall distribution. All statistical flags were retained; zero overall ETo flags does not imply zero within-season flags.

## Seasonal comparison

Summer (n=460) mean ETo was 6.936 mm/day (SD 1.346); winter (n=451) mean was 2.166 mm/day (SD 0.806). The difference was 4.770 mm/day. Other months contribute to the overall sample but not this two-group comparison.

## Correlation

Pearson ETo correlations: solar radiation 0.876; temperature 0.870; humidity -0.617; wind speed 0.507. Higher radiation and temperature were associated with higher ETo; humidity was inversely associated. Because ETo is derived from meteorological variables, these relationships partly reflect the calculation itself. Seasonal and serial dependence limit inference. These are descriptive associations, not causal or predictive evidence.

## Figures and performance

Use outputs/static/histogram.png, heatmap.png and boxplot.png and the two HTML animations in outputs/animations. The numerical results and measured processing time are stored in outputs/tables/. Include real browser screenshots and representative animation frames after testing locally. The manuscript must be transferred to the official IEEE template, expanded with verified literature and completed with actual application testing before submission.
