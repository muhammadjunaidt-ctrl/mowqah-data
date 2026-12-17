# Mowqah open property data

Static JSON files with Saudi open property data for six cities (Riyadh, Jeddah, Makkah, Madinah, Dammam, Al Khobar), served free through GitHub Pages for the Mowqah Dev app and mowqah.com.

Base URL: `https://muhammadjunaidt-ctrl.github.io/mowqah-data/v1/`

| File | Contents |
|---|---|
| `v1/meta.json` | Build time, row counts, date range |
| `v1/names.json` | Every district name (for search) |
| `v1/<city>/districts.json` | District boundaries: `k` key, `ar`/`en` names, `lat`/`lng` centre, `b` rings of `[lat, lng]` |
| `v1/<city>/city.json` | `stats` `[key, year, quarter, deals, median SAR/m²]` (year 0 = whole period, residential, ≥3 deals); `price` REGA city indicators `[unit type, year, quarter, deals, SAR/m²]`; `rules` building rules; `files` key → district file id |
| `v1/<city>/d/<id>.json` | One district: `sales` `[ref, date, classification, properties, price SAR, area m²]` newest first; `rent` `[year, quarter, unit type, contracts, avg yearly rent SAR, rent SAR/m²]` |

Rebuild: `python3 build.py inputs docs`.

## Sources and licences

- **Sales:** Ministry of Justice individual sale records; **rents and city price indicators:** Real Estate General Authority (REGA / Ejar). Saudi government open data, published under the KSA Open Data License (open.data.gov.sa), which allows re-use and redistribution with attribution. Collected via [civillizard/Saudi-Real-Estate-Data](https://github.com/civillizard/Saudi-Real-Estate-Data).
- **District boundaries:** simplified from [homaily/Saudi-Arabia-Regions-Cities-and-Districts](https://github.com/homaily/Saudi-Arabia-Regions-Cities-and-Districts) (GPL-2.0), based on the national address map.
- Note: the MOJ open-data file labelled 2025 Q2 contains 2024 data, so April–June 2025 is not included. Window: Jan–Mar 2025 and Jul 2025–Mar 2026.

These figures are indicative, not valuations.
