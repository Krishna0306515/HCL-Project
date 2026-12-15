# Power BI report specification

## Page 1 — Executive overview

| Visual | Fields |
|---|---|
| KPI card | Student Count |
| KPI card | Average Attendance |
| KPI card | Average Score |
| KPI card | Pass Rate |
| KPI card | Low Attendance Count |
| KPI card | Topper Name |
| Donut chart | Grade |
| Bar chart | Class and Average Score |
| Scatter chart | Attendance and Average Score, color by Risk Status |

Slicers: Class, Grade, Risk Status, Low Attendance Flag.

## Page 2 — Subject analysis

| Visual | Fields |
|---|---|
| Clustered bar chart | Mathematics, Science, English, History averages |
| Matrix | Class, subject averages, pass rate |
| Scatter chart | Attendance and Average Score |
| Table | Student ID, Name, Class, Average Score, Grade, Attendance |

Enable cross-filtering and drill-through from class to student details.

## Page 3 — Student details

| Visual | Fields |
|---|---|
| Table | Student ID, Name, Class, Attendance, all subject marks, Average Score, Grade, Rank |
| KPI card | Incomplete Records |
| Conditional formatting | Attendance below threshold in red |
| Drill-through target | Student ID |

## Data model

- `DimStudent[student_id]` → `StudentResults[student_id]` (1-to-many).
- Hide duplicate keys and technical columns from report view.
- Mark `DimStudent` as the dimension table.
- Use `StudentResults[low_attendance_flag]` for attendance filtering.
