# AZMet data dictionary

Source: https://www.azmet.arizona.edu/about/data-variables

| Original field | Analysis field | Unit / meaning |
|---|---|---|
| meta_station_id | station_id | az01 (Tucson) |
| datetime | date | daily date |
| eto_pen_mon | eto_mm | mm/day, provider-derived Penman–Monteith ETo |
| temp_air_meanC | temp_c | °C, daily mean |
| relative_humidity_mean | humidity_pct | %, daily mean |
| sol_rad_total | solar_mj_m2 | MJ/m²/day |
| wind_spd_mean_mps | wind_m_s | m/s, daily mean |
| meta_needs_review | review_flag | station quality review flag |

The original files contain 75 columns. The analysis selects these fields and keeps other raw columns unchanged in the annual source files. The conservative quality rule retains only false/zero review flags. One missing ETo on 2020-02-18 is excluded. No imputation is performed. IQR flags are not exclusions.
