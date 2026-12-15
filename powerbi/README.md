# Power BI dashboard

1. Open Power BI Desktop and select **Get data > Blank query**.
2. Paste `power_query.m` into the Advanced Editor and update the file path if required.
3. Rename the query to `StudentResults`.
4. Create the star schema:
   - `DimStudent`: `student_id`, `name`, `class`
   - `FactStudentResult`: `student_id`, `attendance`, subject marks, `average_score`, `grade`, `pass_status`, `low_attendance_flag`
5. Create a one-to-many relationship from `DimStudent[student_id]` to `StudentResults[student_id]`.
6. Paste the measures in `measures.dax` into a new measures table.
7. Apply `theme.json` from **View > Themes > Browse for themes**.
8. Build the pages described in `report-specification.md`.
9. Save the final file as `powerbi/Student_Performance_Attendance.pbix`.

The dashboard is designed to consume the same cleaned CSV used by Streamlit and Oracle.
