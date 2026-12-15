# Student Performance and Attendance Dashboard

An industry-grade project for combining student marks and attendance, validating data quality, analyzing performance, and presenting results in Python, Oracle SQL, and Power BI.

## Features

- 200-record deterministic demo dataset
- CSV and Excel upload with cleaning and validation
- Attendance threshold and low-attendance flags
- Subject, class, grade, status, and student filters
- Pass rate and topper views
- Pearson and Spearman correlation analysis
- Absent-mark handling and incomplete status
- Tie-safe overall and class ranking
- Oracle DDL, load scripts, grade procedure, and dashboard views
- Power BI star-schema guide and theme
- Automated pytest coverage
- Two HCLTech-style PDF reports using verified project metrics

## Run the dashboard

```powershell
& ".venv\Scripts\python.exe" -m pip install -r requirements.txt
& ".venv\Scripts\python.exe" -m streamlit run app.py
```

Open `http://localhost:8501`.

## Test

```powershell
& ".venv\Scripts\python.exe" -m pytest -q
```

## Generate PDF reports

```powershell
& ".venv\Scripts\python.exe" generate_reports.py
```

Generated files:

- `reports/2500321530097_KrishnaKumarGupta_Student_Performance_Dashboard.pdf`
- `reports/01_Dataset_Proof_and_Metadata_Report.pdf`

## Input format

Required columns:

```text
student_id, name, class, attendance, mathematics, science, english, history
```

Subject marks may contain `Absent`; these records remain visible as incomplete rather than receiving a zero.

## Project structure

- `app.py`: Streamlit dashboard
- `data_utils.py`: data generation, cleaning, ranking, and analysis
- `sql/`: Oracle schema, load, procedure, and views
- `powerbi/`: dashboard build guide and theme
- `docs/`: problem statement and KPI definitions
- `tests/`: automated tests
- `generate_reports.py`: repeatable PDF report generator
- `reports/`: dashboard and dataset-proof PDFs
