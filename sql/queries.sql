
-- Baton Rouge Crime Data
-- SQL Query Demonstrations


-- QUERY 1: Validate database record counts
-- Demonstrates COUNT and DISTINCT

SELECT
    COUNT(*) AS total_records,
    COUNT(DISTINCT incident_number) AS unique_incidents,
    COUNT(DISTINCT charge_id) AS unique_charges
FROM crime_records;


-- QUERY 2: Records by year
-- Demonstrates date functions and aggregation

SELECT
    strftime('%Y', charge_date) AS year,
    COUNT(*) AS total_records
FROM crime_records
WHERE charge_date IS NOT NULL
GROUP BY year
ORDER BY year;


-- QUERY 3: Most frequent statute categories
-- Demonstrates grouping, sorting, and limiting

SELECT
    statute_category,
    COUNT(*) AS total_records
FROM crime_records
WHERE statute_category IS NOT NULL
GROUP BY statute_category
ORDER BY total_records DESC
LIMIT 10;


-- QUERY 4: Repeated charge identifiers
-- Demonstrates GROUP BY and HAVING

SELECT
    charge_id,
    COUNT(*) AS record_count
FROM crime_records
WHERE charge_id IS NOT NULL
GROUP BY charge_id
HAVING COUNT(*) > 1
ORDER BY record_count DESC;


-- QUERY 5: Record distribution by district
-- Demonstrates CTEs and percentage calculations

WITH district_totals AS (
    SELECT
        district,
        COUNT(*) AS total_records
    FROM crime_records
    WHERE district IS NOT NULL
    GROUP BY district
)

SELECT
    district,
    total_records,
    ROUND(
        100.0 * total_records /
        (SELECT SUM(total_records) FROM district_totals),
        2
    ) AS percentage
FROM district_totals
ORDER BY total_records DESC;
