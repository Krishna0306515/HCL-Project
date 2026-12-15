-- Load the cleaned CSV with SQL*Loader or an external table.
-- Example using an external table:
CREATE TABLE ext_student_result (
    student_id VARCHAR2(20),
    student_name VARCHAR2(100),
    class_name VARCHAR2(20),
    attendance_pct NUMBER,
    mathematics NUMBER,
    science NUMBER,
    english NUMBER,
    history NUMBER
)
ORGANIZATION EXTERNAL (
    TYPE ORACLE_LOADER
    DEFAULT DIRECTORY student_data_dir
    ACCESS PARAMETERS (
        RECORDS DELIMITED BY NEWLINE
        SKIP 1
        FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
        MISSING FIELD VALUES ARE NULL
    )
    LOCATION ('student_data.csv')
);

MERGE INTO dim_student d
USING (SELECT DISTINCT student_id, student_name, class_name FROM ext_student_result) s
ON (d.student_id = s.student_id)
WHEN NOT MATCHED THEN INSERT (student_id, student_name, class_name)
VALUES (s.student_id, s.student_name, s.class_name);

MERGE INTO fact_student_result f
USING (
    SELECT d.student_key, e.attendance_pct, e.mathematics, e.science, e.english, e.history
    FROM ext_student_result e
    JOIN dim_student d ON d.student_id = e.student_id
) s
ON (f.student_key = s.student_key)
WHEN NOT MATCHED THEN INSERT (
    student_key, attendance_pct, mathematics, science, english, history
) VALUES (
    s.student_key, s.attendance_pct, s.mathematics, s.science, s.english, s.history
);
