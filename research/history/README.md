# San Francisco housing history

[Explore eight policy dates](https://maraalexeev.github.io/sf-zoning/history/) · [Download all annual figures](../../docs/history/housing.csv) · [Read the dated accounts and their sources](laws.json)

The page follows selected changes relevant to this zoning study. Seven dates mark legal changes. January 16, 2018 marks enforcement of an existing registration requirement. For the 2022 fourplex law the code history and the Planning Department summary differ by one day. The chart uses the code date and shows both in the story.

The six charts cover San Francisco city and county. The comparison under each chart takes the nearest observation strictly before the policy year and the nearest strictly after. This skips the transition year and leaves unavailable comparisons blank. Annual points sit at their year label. The dashed marker uses the date within the year. Homeless counts are separate observations taken in January. Pointing or using the year slider changes the readout without moving the law date.

A citywide before-and-after difference combines the law with everything else that happened. Projects already underway, changing interest rates and pandemic disruptions all matter. Each account identifies what can actually be checked, including the [short-term rental study](https://doi.org/10.1111/1540-6229.12537) that compared nearby cities. Counts from reporting are dated snapshots. No story assumes that a particular wording conflict caused a permit outcome.

## Rebuild

Run `python3 research/history/build.py` from the repository root with Python 3.9 or later. It validates the saved aggregate inputs, produces the annual CSV and embeds the data, story text and accessible table in [the static page](../../docs/history/index.html). Edit [the template](template.html) or [the policy records](laws.json) and rebuild. The chart code and styles live in [docs/history](../../docs/history). The site needs no API key, external chart service or tracking script.

## Annual data

Blank fields mean unavailable. Monetary values without a suffix use the dollars of the survey year. Fields ending in `_real` use 2025 dollars. Estimates are descriptive. Small differences can be within survey uncertainty.

- **Values, rent and occupancy.** [acs.csv](acs.csv) contains American Community Survey one-year estimates for San Francisco County, state 06, county 075. B25077 is the median owner estimate for owner-occupied homes. B25064 is median monthly gross rent including applicable utility costs for cash renters. B25002 gives total, occupied and vacant units. Occupancy is 100 times occupied divided by total. Fields ending in `_moe` are published 90% margins of error. We do not derive a separate margin for the ratio. The Census Bureau [withheld standard 2020 one-year estimates](https://www.census.gov/data/developers/data-sets/acs-1year/2020.html).
- **Original Census files.** [acs-files.csv](acs-files.csv) lists each table, public source URL, geography record and starting column (one-based). Through 2019, find the county in the geography file and match its logical record number in column six of the estimate and margin files inside each ZIP. Read three cells for B25002 and one for each median. From 2021, select GEO_ID 0500000US06075 from the pipe-delimited table. Estimate and margin columns alternate.
- **Inflation.** [cpi.csv](cpi.csv) is the national, all-items, unadjusted monthly [BLS CPI-U via FRED](https://fred.stlouisfed.org/series/CPIAUCNS). Multiply by the 2025 annual mean divided by the survey-year mean. The 2025 mean uses 11 published observations because [October is missing](https://www.bls.gov/cpi/factsheets/approximating-missing-data.htm). The housing download includes the index and adjusted margins.
- **Homes built.** [builds.csv](builds.csv) transcribes Table 2 of the [2025 SF Housing Inventory](https://sfplanning.org/sites/default/files/resources/2026-04/2025_Housing_Inventory.pdf#page=25). The chart uses completed new construction. Net change adds alterations and subtracts demolitions. Authorizations are a separate series. The build checks all 20 row identities and both totals. Table 9 counts completed or legalized accessory apartments. Those figures should never be added to Table 2 as separate gains.
- **Homelessness.** [pit.csv](pit.csv) uses the sheltered and unsheltered totals for full local count years. For 2007–2019 see the [CA-501 compilation of HUD data](https://homeless.sybilsolutions.ai/coc/CA-501.html) and the city’s [2015–2019 summary](https://hsh.sfgov.org/wp-content/uploads/2020/01/ExecutiveSummary_SanFrancisco2019.pdf). For 2022, 2024 and 2026 see the [2026 report, page 12](https://media.api.sf.gov/documents/San_Francisco_2026_Point-in-Time_Count_Report.pdf#page=12). We omit years with only partial updates or carried-forward unsheltered totals. One night cannot capture everyone who experienced homelessness that year. Outreach and youth and family counting methods have varied.

## How we estimated mean housing age

[assessor.csv](assessor.csv) contains [grouped residential roll totals](https://data.sf.gov/resource/wv5m-vpq2.json?%24select=closed_roll_year,year_property_built,sum%28number_of_units%29&%24where=use_code%20in%20%28%27SRES%27,%27MRES%27%29%20and%20number_of_units%3E0&%24group=closed_roll_year,year_property_built&%24limit=50000). For each roll, multiply roll year minus construction year by recorded units, sum and divide by included units. Keep SRES and MRES records with positive counts and years from 1800 through the roll year. The average describes recorded units. It can change with tax classifications and coverage. A modern renovation does not necessarily change the recorded construction date.

A check of [large records](https://data.sf.gov/resource/wv5m-vpq2.json?%24select=closed_roll_year,year_property_built,number_of_units,count%28%2A%29&%24where=use_code%20in%20%28%27SRES%27,%27MRES%27%29%20and%20number_of_units%3E2000&%24group=closed_roll_year,year_property_built,number_of_units) found one entry claiming 50,000 units built in 1907 in each of 2022 and 2023. The next largest recorded count across the rolls was 2,135. We omitted the two extreme entries as implausible and retained the [grouped evidence](large-records.json). We did not guess replacement counts.

| Roll | Mean including the entry | Chart mean |
| --- | ---: | ---: |
| 2022 | 86.76 years | 82.43 years |
| 2023 | 87.12 years | 82.76 years |

The download preserves `age_raw` before this adjustment, `age` after it, `age_units` used, total `age_excluded` and the subset `age_outlier_units`. The assessor series begins in 2007. Its coverage differs from the Census universe.
