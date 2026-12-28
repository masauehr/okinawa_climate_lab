-- GSOD: 沖縄の地点で、最高・最低気温がある日数を年ごとに数える（未実行）
-- stn は WMO 地点番号の後ろに 0 を付けた値。9999.9 は欠測
SELECT
  stn,
  _TABLE_SUFFIX AS year,
  COUNTIF(max != 9999.9) AS tmax_days,
  COUNTIF(min != 9999.9) AS tmin_days
FROM `bigquery-public-data.noaa_gsod.gsod*`
WHERE stn IN ('479360', '479400', '479290', '479180', '479270', '479450')
GROUP BY stn, year
ORDER BY stn, year;
