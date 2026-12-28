-- GSOD: 猛暑日（最高35℃以上）と熱帯夜（最低25℃以上）の年別日数
-- 気温は華氏（77.0°F=25℃、95.0°F=35℃）。日の区切りは日本の日界と違う可能性がある
SELECT
  stn,
  _TABLE_SUFFIX AS year,
  COUNTIF(max != 9999.9) AS tmax_days,
  COUNTIF(max != 9999.9 AND max >= 95.0) AS hot_days,
  COUNTIF(min != 9999.9) AS tmin_days,
  COUNTIF(min != 9999.9 AND min >= 77.0) AS tropical_nights
FROM `bigquery-public-data.noaa_gsod.gsod*`
WHERE stn IN ('479360', '479180', '479270', '479450')
  AND _TABLE_SUFFIX BETWEEN '1973' AND '2024'
GROUP BY stn, year
ORDER BY stn, year;
