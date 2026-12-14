-- Q1. Shortlist and selection rate by branch (CASE WHEN + aggregates)
SELECT s.branch,
       COUNT(*) AS applications,
       ROUND(100.0 * SUM(CASE WHEN a.status IN ('Shortlisted','Selected') THEN 1 ELSE 0 END) / COUNT(*), 1) AS shortlist_rate_pct,
       ROUND(100.0 * SUM(CASE WHEN a.status = 'Selected' THEN 1 ELSE 0 END) / COUNT(*), 1) AS selection_rate_pct
FROM applications a
JOIN students s ON s.student_id = a.student_id
GROUP BY s.branch
ORDER BY selection_rate_pct DESC;

-- Q2. Branch x sector selection rate (shows where each branch is favoured)
SELECT s.branch, c.sector,
       COUNT(*) AS applications,
       ROUND(100.0 * SUM(CASE WHEN a.status = 'Selected' THEN 1 ELSE 0 END) / COUNT(*), 1) AS selection_rate_pct
FROM applications a
JOIN students s  ON s.student_id = a.student_id
JOIN companies c ON c.company_id = a.company_id
GROUP BY s.branch, c.sector
HAVING COUNT(*) >= 30
ORDER BY s.branch, selection_rate_pct DESC;

-- Q3. CGPA bands vs outcome (CTE + CASE bucketing)
WITH banded AS (
    SELECT a.status,
           CASE WHEN s.cgpa >= 9 THEN '9.0+'
                WHEN s.cgpa >= 8 THEN '8.0-8.99'
                WHEN s.cgpa >= 7 THEN '7.0-7.99'
                ELSE 'below 7.0' END AS cgpa_band
    FROM applications a JOIN students s ON s.student_id = a.student_id
)
SELECT cgpa_band, COUNT(*) AS applications,
       ROUND(100.0 * SUM(status = 'Selected') / COUNT(*), 1) AS selection_rate_pct
FROM banded
GROUP BY cgpa_band
ORDER BY cgpa_band DESC;

-- Q4. Top 3 companies by selection rate within each sector (window function RANK)
WITH company_stats AS (
    SELECT c.sector, c.name,
           COUNT(*) AS applications,
           ROUND(100.0 * SUM(a.status = 'Selected') / COUNT(*), 1) AS selection_rate_pct
    FROM applications a JOIN companies c ON c.company_id = a.company_id
    GROUP BY c.company_id
    HAVING COUNT(*) >= 50
), ranked AS (
    SELECT *, RANK() OVER (PARTITION BY sector ORDER BY selection_rate_pct DESC) AS rnk
    FROM company_stats
)
SELECT sector, name, applications, selection_rate_pct, rnk
FROM ranked WHERE rnk <= 3
ORDER BY sector, rnk;

-- Q5. Monthly applications with running total and month-over-month change (SUM OVER, LAG)
WITH monthly AS (
    SELECT strftime('%Y-%m', applied_on) AS month, COUNT(*) AS applications
    FROM applications GROUP BY month
)
SELECT month, applications,
       SUM(applications) OVER (ORDER BY month) AS running_total,
       applications - LAG(applications) OVER (ORDER BY month) AS change_vs_prev_month
FROM monthly
ORDER BY month;

-- Q6. Each student's best-paying offer and rank among their branch (ROW_NUMBER, JOIN)
WITH offers AS (
    SELECT s.student_id, s.branch, c.name AS company, c.ctc_lpa,
           ROW_NUMBER() OVER (PARTITION BY s.student_id ORDER BY c.ctc_lpa DESC) AS rn
    FROM applications a
    JOIN students s  ON s.student_id = a.student_id
    JOIN companies c ON c.company_id = a.company_id
    WHERE a.status = 'Selected'
)
SELECT branch, COUNT(*) AS students_with_offer,
       ROUND(AVG(ctc_lpa), 2) AS avg_best_ctc_lpa,
       MAX(ctc_lpa) AS highest_ctc_lpa
FROM offers WHERE rn = 1
GROUP BY branch
ORDER BY avg_best_ctc_lpa DESC;

-- Q7. Students with 10+ applications and zero selections (anti-join pattern with HAVING)
SELECT s.student_id, s.branch, s.cgpa, COUNT(*) AS applications
FROM students s
JOIN applications a ON a.student_id = s.student_id
GROUP BY s.student_id
HAVING COUNT(*) >= 10 AND SUM(a.status = 'Selected') = 0
ORDER BY applications DESC
LIMIT 20;
