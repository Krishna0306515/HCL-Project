# Problem statement and KPI definitions

## Problem

Education teams need a dependable view of academic performance and attendance so that students at risk can be identified early.

## KPIs

- **Student count:** number of valid student records.
- **Average attendance:** mean attendance percentage.
- **Average score:** mean of available subject marks.
- **Pass rate:** percentage of complete records with an average of at least 40%.
- **Low-attendance count:** students below the configured threshold.
- **Top performer:** student with the highest average score.
- **Incomplete records:** students with one or more absent subject marks.

## Acceptance criteria

- Grade calculations match manual checks for 20 sampled students.
- Low-attendance flags are produced at the configured threshold.
- Pass-rate and topper views are available.
- Absent marks remain visible and produce an incomplete status.
- Tied scores receive the same rank, with the next rank preserving gaps.
