CREATE OR REPLACE PROCEDURE calculate_student_results (
    p_attendance_threshold IN NUMBER DEFAULT 75
) IS
BEGIN
    MERGE INTO fact_student_result f
    USING (
        SELECT
            result_key,
            (COALESCE(mathematics, 0) + COALESCE(science, 0) +
             COALESCE(english, 0) + COALESCE(history, 0)) /
            NULLIF(
                (CASE WHEN mathematics IS NOT NULL THEN 1 ELSE 0 END +
                 CASE WHEN science IS NOT NULL THEN 1 ELSE 0 END +
                 CASE WHEN english IS NOT NULL THEN 1 ELSE 0 END +
                 CASE WHEN history IS NOT NULL THEN 1 ELSE 0 END),
                0
            ) AS calculated_average,
            CASE
                WHEN mathematics IS NULL OR science IS NULL OR english IS NULL OR history IS NULL THEN 'N/A'
                WHEN (COALESCE(mathematics, 0) + COALESCE(science, 0) +
                      COALESCE(english, 0) + COALESCE(history, 0)) / 4 >= 90 THEN 'A+'
                WHEN (COALESCE(mathematics, 0) + COALESCE(science, 0) +
                      COALESCE(english, 0) + COALESCE(history, 0)) / 4 >= 80 THEN 'A'
                WHEN (COALESCE(mathematics, 0) + COALESCE(science, 0) +
                      COALESCE(english, 0) + COALESCE(history, 0)) / 4 >= 70 THEN 'B'
                WHEN (COALESCE(mathematics, 0) + COALESCE(science, 0) +
                      COALESCE(english, 0) + COALESCE(history, 0)) / 4 >= 60 THEN 'C'
                ELSE 'D'
            END AS calculated_grade,
            CASE
                WHEN mathematics IS NULL OR science IS NULL OR english IS NULL OR history IS NULL THEN 'Pending'
                WHEN (COALESCE(mathematics, 0) + COALESCE(science, 0) +
                      COALESCE(english, 0) + COALESCE(history, 0)) / 4 >= 40 THEN 'Pass'
                ELSE 'Fail'
            END AS calculated_pass_status,
            CASE WHEN attendance_pct < p_attendance_threshold THEN 'Y' ELSE 'N' END AS calculated_flag
        FROM fact_student_result
    ) s
    ON (f.result_key = s.result_key)
    WHEN MATCHED THEN UPDATE SET
        f.average_score = s.calculated_average,
        f.grade = s.calculated_grade,
        f.pass_status = s.calculated_pass_status,
        f.low_attendance_flag = s.calculated_flag;
END;
/
