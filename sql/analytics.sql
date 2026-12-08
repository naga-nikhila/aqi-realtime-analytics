-- Q1: Latest reading per city
SELECT c.city_name, r.recorded_at, r.aqi
FROM readings r
JOIN cities c ON c.city_id = r.city_id
WHERE r.recorded_at = (
    SELECT MAX(r2.recorded_at) FROM readings r2 WHERE r2.city_id = r.city_id
)
ORDER BY r.aqi DESC;

-- Q2: Average, min and max AQI per city
SELECT c.city_name,
       COUNT(*) AS readings,
       ROUND(AVG(r.aqi), 1) AS avg_aqi,
       MIN(r.aqi) AS min_aqi,
       MAX(r.aqi) AS max_aqi
FROM readings r
JOIN cities c ON c.city_id = r.city_id
GROUP BY c.city_name
ORDER BY avg_aqi DESC;

-- Q3: AQI category counts per city (CASE WHEN)
SELECT c.city_name,
       SUM(CASE WHEN r.aqi <= 50 THEN 1 ELSE 0 END)  AS good,
       SUM(CASE WHEN r.aqi BETWEEN 51 AND 100 THEN 1 ELSE 0 END)  AS moderate,
       SUM(CASE WHEN r.aqi BETWEEN 101 AND 150 THEN 1 ELSE 0 END) AS unhealthy_sensitive,
       SUM(CASE WHEN r.aqi > 150 THEN 1 ELSE 0 END)  AS unhealthy_or_worse
FROM readings r
JOIN cities c ON c.city_id = r.city_id
GROUP BY c.city_name;

-- Q4: Rank cities by AQI within each day (window function)
SELECT substr(r.recorded_at, 1, 10) AS day,
       c.city_name,
       r.aqi,
       RANK() OVER (PARTITION BY substr(r.recorded_at, 1, 10) ORDER BY r.aqi DESC) AS pollution_rank
FROM readings r
JOIN cities c ON c.city_id = r.city_id
ORDER BY day DESC, pollution_rank;

-- Q5: Change since the previous reading (LAG)
SELECT c.city_name, r.recorded_at, r.aqi,
       r.aqi - LAG(r.aqi) OVER (PARTITION BY r.city_id ORDER BY r.recorded_at) AS change_from_previous
FROM readings r
JOIN cities c ON c.city_id = r.city_id
ORDER BY c.city_name, r.recorded_at;

-- Q6: Moving average of the last 3 readings (window frame)
SELECT c.city_name, r.recorded_at, r.aqi,
       ROUND(AVG(r.aqi) OVER (
           PARTITION BY r.city_id
           ORDER BY r.recorded_at
           ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
       ), 1) AS moving_avg_3
FROM readings r
JOIN cities c ON c.city_id = r.city_id
ORDER BY c.city_name, r.recorded_at;

-- Q7: Average AQI by hour of day (needs a day or more of data)
SELECT CAST(substr(r.recorded_at, 12, 2) AS INTEGER) AS hour_of_day,
       ROUND(AVG(r.aqi), 1) AS avg_aqi,
       COUNT(*) AS readings
FROM readings r
GROUP BY hour_of_day
ORDER BY hour_of_day;

-- Q8: Cities whose AQI jumped by more than 50 since the previous reading (CTE)
WITH changes AS (
    SELECT r.city_id, r.recorded_at, r.aqi,
           r.aqi - LAG(r.aqi) OVER (PARTITION BY r.city_id ORDER BY r.recorded_at) AS delta
    FROM readings r
)
SELECT c.city_name, ch.recorded_at, ch.aqi, ch.delta
FROM changes ch
JOIN cities c ON c.city_id = ch.city_id
WHERE ch.delta > 50
ORDER BY ch.delta DESC;