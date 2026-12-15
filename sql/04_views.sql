CREATE OR REPLACE VIEW vw_student_dashboard AS
SELECT
    d.student_id,
    d.student_name,
    d.class_name,
    f.attendance_pct,
    f.mathematics,
    f.science,
    f.english,
    f.history,
    f.average_score,
    f.grade,
    f.pass_status,
    f.low_attendance_flag,
    RANK() OVER (ORDER BY f.average_score DESC) AS overall_rank,
    RANK() OVER (PARTITION BY d.class_name ORDER BY f.average_score DESC) AS class_rank
FROM dim_student d
JOIN fact_student_result f ON f.student_key = d.student_key;

CREATE OR REPLACE VIEW vw_class_summary AS
SELECT
    class_name,
    COUNT(*) AS student_count,
    ROUND(AVG(attendance_pct), 1) AS average_attendance,
    ROUND(AVG(average_score), 1) AS average_score,
    ROUND(100 * AVG(CASE WHEN pass_status = 'Pass' THEN 1 ELSE 0 END), 1) AS pass_rate,
    SUM(CASE WHEN low_attendance_flag = 'Y' THEN 1 ELSE 0 END) AS low_attendance_count
FROM vw_student_dashboard
GROUP BY class_name;
