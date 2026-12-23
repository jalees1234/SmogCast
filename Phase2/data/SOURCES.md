# Lahore input audit • CC425
## Primary hourly data
Ali Hussnain Nawaz, Lahore Weather & AQI Dataset from Open-Meteo API, Kaggle, Apache 2.0 per listing. Licence copy included. Credit Open-Meteo and its upstream data providers. Retain this attribution with the extracts.
https://www.kaggle.com/datasets/alihussnainnawaz/lahore-weather-and-aqi-dataset-from-open-meteo-api
Original dataset.csv (20,448 data rows) SHA256 860a804f9a96a0fb414f50d07d0470bff158429d089aec0cf96032e4a8b9bd2d
Open-Meteo air-quality products are model data. Do not label them as station observations. https://open-meteo.com/en/docs/air-quality-api

## Changes and reproduction
1. From dataset.csv take time, pm2_5, wind_speed_10m and wind_direction_10m. For 1 Nov 2023 through 29 Feb 2024 compare wind columns with the following GMT query. Retain credit to Open-Meteo, CC BY 4.0 https://creativecommons.org/licenses/by/4.0/
https://archive-api.open-meteo.com/v1/archive?latitude=31.5204&longitude=74.3587&start_date=2023-11-01&end_date=2024-02-29&hourly=wind_speed_10m,wind_direction_10m&wind_speed_unit=kmh&timezone=GMT
2. All 2,904 timestamp pairs matched for both wind columns. The Kaggle description labels speed m/s but these values match km/h exactly. We therefore interpret the shared time column as UTC and wind speed as km/h. PM time alignment is assumed from that shared column. No raw speeds were clipped. With angle in radians clockwise from north, u east = −(speed/3.6) sin(angle), v north = −(speed/3.6) cos(angle).
3. Scan complete windows at 13:00 UTC (18:00 Pakistan) daily in order. Skip any mismatch or component magnitude over 3 m/s, then overlaps. Keep the first 16 eligible windows. See selection.csv. Selection excludes high winds and is unsuitable for claims about all weather. No filtering on pollution or runtime.
4. lahore_768.csv contains the selected records and derived components, case ID and zero-based hour. first48.csv is its first case. IDs and hours are bookkeeping. No generated environmental readings. Absolute component maxima are 2.889085 and 2.897777 m/s. PM2.5 range 23.0–187.7 µg/m³. cases.csv summarizes the input only. Counts use strict > in µg/m³. They count hourly readings, not cells.
5. Each case uses 48 hourly wind intervals. Do not join cases end to end or treat them as a common-start forecast ensemble. Do not feed future PM values to a model scored against the same values. For an end-of-hour comparison, hour 1 corresponds to source index 1, not index 0. The terminal 48-hour target needs one extra timestamp from the source.

## Separate station evidence
https://www.kaggle.com/datasets/ranaahmadkamran/lahore-air-quality-2019-2025
StateAir Lahore US Diplomatic Post via OpenAQ, Kaggle mirror by ranaahmadkamran. Source lahore_air_quality.csv SHA256 a317e31b15fa92b6a2293c1526e94d8a8178e3539891e3c0738d15b007e0abde
Inspection of 2 Nov–2 Dec 2023 inclusive yielded 31 daily values with at least 96% coverage and mean 241.85 µg/m³. Different sampling and values from the model. This is context only, not a numerical reference or matched forecast score. Station CSV redistribution terms unclear so use the linked original if required. Do not repeat a daily reading as 24 observed hours.

## Scope
Neither source supplies a spatial initial field, a physical emissions inventory, eastern inflow, district mask, school locations, population grid or a same-start ensemble. Resolve these before claiming full compliance. Only the CSV inputs have been checked. No solver or runtime has been verified.
