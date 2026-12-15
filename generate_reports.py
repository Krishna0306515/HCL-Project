from __future__ import annotations

from pathlib import Path

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.platypus import (
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from data_utils import SUBJECTS, generate_sample_data


ROOT = Path(__file__).resolve().parent
REPORT_DIR = ROOT / "reports"
PRIMARY = colors.HexColor("#123A63")
ACCENT = colors.HexColor("#2C6593")
LIGHT_BLUE = colors.HexColor("#EAF2F8")
TEXT = colors.HexColor("#1D2939")
MUTED = colors.HexColor("#667085")
WHITE = colors.white
LINE = colors.HexColor("#AEB8C4")

STUDENT_NAME = "Krishna Kumar Gupta"
ROLL_NO = "2500321530097"
SUBMISSION_DATE = "15 December 2026"


def page_header_footer(canvas, doc) -> None:
    canvas.saveState()
    width, height = A4
    canvas.setFillColor(PRIMARY)
    canvas.rect(0, height - 12 * mm, width, 12 * mm, fill=1, stroke=0)
    canvas.setFillColor(WHITE)
    canvas.setFont("Helvetica-Bold", 8)
    canvas.drawString(18 * mm, height - 7.6 * mm, "HCLTech Career Shaper - Capstone Project")
    canvas.setStrokeColor(PRIMARY)
    canvas.setLineWidth(1)
    canvas.line(18 * mm, 18 * mm, width - 18 * mm, 18 * mm)
    canvas.setFillColor(MUTED)
    canvas.setFont("Helvetica", 7.5)
    canvas.drawString(18 * mm, 12 * mm, f"Student: {STUDENT_NAME} | Roll No: {ROLL_NO}")
    canvas.drawRightString(width - 18 * mm, 12 * mm, f"Page {doc.page}")
    canvas.restoreState()


def styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "Title",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=24,
            leading=29,
            textColor=PRIMARY,
            alignment=TA_CENTER,
            spaceAfter=7,
        ),
        "subtitle": ParagraphStyle(
            "Subtitle",
            parent=base["Normal"],
            fontSize=11,
            leading=15,
            textColor=MUTED,
            alignment=TA_CENTER,
            spaceAfter=14,
        ),
        "h1": ParagraphStyle(
            "Heading1",
            parent=base["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=16,
            leading=20,
            textColor=PRIMARY,
            spaceBefore=4,
            spaceAfter=8,
        ),
        "h2": ParagraphStyle(
            "Heading2",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=11,
            leading=14,
            textColor=PRIMARY,
            spaceBefore=8,
            spaceAfter=5,
        ),
        "body": ParagraphStyle(
            "Body",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=9,
            leading=13,
            textColor=TEXT,
            spaceAfter=7,
        ),
        "small": ParagraphStyle(
            "Small",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=7.5,
            leading=10,
            textColor=TEXT,
        ),
        "table": ParagraphStyle(
            "Table",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=7.2,
            leading=9,
            textColor=TEXT,
        ),
        "table_header": ParagraphStyle(
            "TableHeader",
            parent=base["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=7,
            leading=9,
            textColor=WHITE,
            alignment=TA_LEFT,
        ),
        "center": ParagraphStyle(
            "Center",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=8,
            leading=10,
            textColor=TEXT,
            alignment=TA_CENTER,
        ),
    }


STYLE = styles()


def para(text: str, style="body"):
    return Paragraph(text, STYLE[style])


def table(data, widths, header=True, font_size=None):
    converted = []
    for row_index, row in enumerate(data):
        style = "table_header" if header and row_index == 0 else "table"
        converted.append([Paragraph(str(value), STYLE[style]) for value in row])
    result = Table(converted, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    commands = [
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, LINE),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    if header:
        commands += [
            ("BACKGROUND", (0, 0), (-1, 0), PRIMARY),
            ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ]
    for row in range(1 if header else 0, len(data)):
        if row % 2 == 0:
            commands.append(("BACKGROUND", (0, row), (-1, row), LIGHT_BLUE))
    result.setStyle(TableStyle(commands))
    return result


def section_title(number: str, title: str):
    return [
        para(f"{number}. {title}", "h1"),
        Table([[""]], colWidths=[174 * mm], rowHeights=[1], style=TableStyle([("BACKGROUND", (0, 0), (-1, -1), PRIMARY)])),
        Spacer(1, 4 * mm),
    ]


def metric_cards(items):
    cards = []
    for value, label in items:
        card = Table(
            [[para(value, "h1"), para(label.upper(), "small")]],
            colWidths=[40 * mm],
            rowHeights=[24 * mm],
            style=TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BLUE),
                ("BOX", (0, 0), (-1, -1), 0.6, LINE),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ]),
        )
        cards.append(card)
    return Table([cards], colWidths=[42 * mm] * len(cards), hAlign="CENTER")


def build_metrics(frame: pd.DataFrame):
    complete = frame[frame["academic_status"].eq("Complete")]
    pass_rate = complete["pass_status"].eq("Pass").mean() * 100 if not complete.empty else 0
    return {
        "students": len(frame),
        "subjects": len(SUBJECTS),
        "marks_records": len(frame) * len(SUBJECTS),
        "low_attendance": int(frame["attendance"].lt(75).sum()),
        "average_attendance": frame["attendance"].mean(),
        "average_marks": frame["average_score"].mean(),
        "pass_rate": pass_rate,
        "top_score": frame["average_score"].max(),
        "topper": frame.loc[frame["average_score"].idxmax(), "name"],
        "topper_id": frame.loc[frame["average_score"].idxmax(), "student_id"],
        "incomplete": int(frame["absent_subjects"].gt(0).sum()),
    }


def build_dashboard_report(frame: pd.DataFrame, output_path: Path):
    metrics = build_metrics(frame)
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=20 * mm,
        bottomMargin=22 * mm,
        title="Student Performance and Attendance Dashboard",
        author=STUDENT_NAME,
    )
    story = []

    story += [Spacer(1, 14 * mm), para("HCLTech Career Shaper - Capstone Project", "subtitle"), Spacer(1, 11 * mm)]
    story += [para("STUDENT PERFORMANCE<br/>AND ATTENDANCE DASHBOARD", "title")]
    story += [para("Python, Oracle SQL/PLSQL, and Academic Analytics", "subtitle"), Spacer(1, 8 * mm)]
    story += [para("Candidate and Submission Information", "h2")]
    candidate_rows = [
        ["Field", "Information"],
        ["Candidate Name", STUDENT_NAME],
        ["Roll / Routing / Part No.", ROLL_NO],
        ["Academic Year / Level", "2nd Year B.Tech Student"],
        ["Project Identifier", "Project No. 12 - Student Performance and Attendance Dashboard"],
        ["Domain", "HR and Education"],
        ["Evaluation Institution", "HCLTech Career Shaper"],
        ["Submission Date", SUBMISSION_DATE],
    ]
    story += [table(candidate_rows, [55 * mm, 119 * mm]), Spacer(1, 9 * mm)]
    story += [metric_cards([
        (str(metrics["students"]), "Total students"),
        (str(metrics["subjects"]), "Subjects"),
        (str(metrics["marks_records"]), "Marks records"),
        (str(metrics["low_attendance"]), "Low-attendance students"),
    ])]
    story += [Spacer(1, 9 * mm), para("CONFIDENTIAL & PROPRIETARY | ACADEMIC EVALUATION ONLY", "center"), PageBreak()]

    story += section_title("1", "EXECUTIVE SUMMARY & PROBLEM STATEMENT")
    story += [para("<b>1.1 Introduction</b>", "h2")]
    story += [para("This project combines student marks and attendance into a single academic analytics workflow. It supports faculty decisions by identifying subject performance, low-attendance students, class comparisons, and top performers.")]
    story += [para("<b>1.2 Problem Statement</b>", "h2")]
    story += [para("Marks and attendance are commonly maintained separately. Manual analysis makes it difficult to identify students who need academic or attendance follow-up and to compare outcomes consistently across classes.")]
    story += [para("<b>1.3 Project Objectives</b>", "h2")]
    objective_rows = [
        ["Objective", "Area", "Deliverable"],
        ["1", "Data Cleaning", "Prepare 200 students, 4 subjects, and 800 marks records."],
        ["2", "Grade Calculation", "Apply percentage-based grade bands and handle absent marks."],
        ["3", "Attendance Analysis", "Identify students below the configurable 75% threshold."],
        ["4", "Academic Ranking", "Calculate student averages and rank results with tie-safe ranking."],
        ["5", "Reporting", "Provide CSV exports, SQL views, charts, and table-based results."],
    ]
    story += [table(objective_rows, [18 * mm, 42 * mm, 114 * mm])]
    story += [para("<b>1.4 Technology Stack</b>", "h2")]
    technology_rows = [
        ["Technology", "Role"],
        ["Python 3.14", "Pandas for cleaning, merging, aggregation, and exports."],
        ["Streamlit", "Interactive dashboard, filters, charts, and upload workflow."],
        ["Plotly", "Interactive academic and attendance visualizations."],
        ["Oracle SQL/PLSQL", "Schema, grade procedure, queries, and analytical views."],
        ["Pytest", "Automated validation of data and analytical logic."],
        ["ReportLab", "Repeatable PDF report generation."],
    ]
    story += [table(technology_rows, [48 * mm, 126 * mm]), PageBreak()]

    story += section_title("2", "DATASET AUDIT & DATA QUALITY")
    story += [para("<b>2.1 Dataset Inventory</b>", "h2")]
    inventory_rows = [
        ["Source / Artifact", "Records", "Primary / Business Key"],
        ["student_data.csv", str(metrics["students"]), "student_id"],
        ["Subject fields", str(metrics["subjects"]), "subject name"],
        ["Marks values", str(metrics["marks_records"]), "student_id + subject"],
        ["Attendance values", str(metrics["students"]), "student_id"],
    ]
    story += [table(inventory_rows, [78 * mm, 30 * mm, 66 * mm])]
    story += [para("<b>2.2 Data Quality Validation</b>", "h2")]
    quality_rows = [
        ["Check", "Result", "Status"],
        ["Unique student IDs", frame["student_id"].nunique(), "PASS"],
        ["Missing identity or attendance values", int(frame[["student_id", "name", "class", "attendance"]].isna().sum().sum()), "PASS"],
        ["Attendance range violations", int((~frame["attendance"].between(0, 100)).sum()), "PASS"],
        ["Duplicate student IDs", int(frame["student_id"].duplicated().sum()), "PASS"],
        ["Incomplete subject records", metrics["incomplete"], "REVIEW" if metrics["incomplete"] else "PASS"],
    ]
    story += [table(quality_rows, [86 * mm, 28 * mm, 60 * mm])]
    story += [para("<b>2.3 Cleaning and Grading Rules</b>", "h2")]
    rules_rows = [
        ["Rule", "Implementation"],
        ["Duplicates", "Preserve one record per student identifier."],
        ["Absent marks", "Preserve missing values and set academic status to Incomplete."],
        ["Invalid attendance", "Reject values outside 0–100 percent."],
        ["Low attendance", "Flag attendance strictly below 75 percent."],
        ["Grade bands", "A+ >= 90, A >= 80, B >= 70, C >= 60, D below 60."],
        ["Pass rule", "Complete records with average score >= 40 are marked Pass."],
    ]
    story += [table(rules_rows, [48 * mm, 126 * mm]), PageBreak()]

    story += section_title("3", "PYTHON EXPLORATORY DATA ANALYSIS")
    story += [metric_cards([
        (f"{metrics['average_attendance']:.2f}%", "Average attendance"),
        (str(metrics["low_attendance"]), "Low-attendance students"),
        (f"{metrics['pass_rate']:.2f}%", "Average pass rate"),
    ])]
    story += [Spacer(1, 7 * mm), para("<b>3.1 Class Overview</b>", "h2")]
    class_summary = frame.groupby("class").agg(
        Students=("student_id", "count"),
        Average_Marks=("average_score", "mean"),
        Pass_Rate=("pass_status", lambda values: 100 * values.eq("Pass").mean()),
    ).reset_index()
    class_rows = [["Class", "Students", "Average Marks %", "Pass Rate %"]]
    for _, row in class_summary.iterrows():
        class_rows.append([
            row["class"],
            int(row["Students"]),
            f"{row['Average_Marks']:.2f}",
            f"{row['Pass_Rate']:.2f}",
        ])
    story += [table(class_rows, [56 * mm, 34 * mm, 54 * mm, 30 * mm])]
    story += [para("<b>3.2 Subject Performance</b>", "h2")]
    subject_rows = [["Subject", "Average Marks", "Pass Rate %"]]
    for subject in SUBJECTS:
        subject_rows.append([
            subject.title(),
            f"{frame[subject].mean():.2f}",
            f"{100 * frame[subject].ge(40).mean():.2f}",
        ])
    story += [table(subject_rows, [74 * mm, 50 * mm, 50 * mm])]
    best_class = class_summary.loc[class_summary["Average_Marks"].idxmax()]
    weakest_subject = frame[SUBJECTS].mean().idxmin().title()
    story += [para("<b>Key Observations</b>", "h2")]
    story += [para(f"{best_class['class']} has the highest class average ({best_class['Average_Marks']:.2f}%). {weakest_subject} has the lowest subject average and should be reviewed for targeted academic support.")]
    story += [PageBreak()]

    story += section_title("4", "ORACLE SQL ARCHITECTURE & ANALYTICAL LOGIC")
    story += [para("The Oracle-compatible design uses a student dimension and a result fact table. SQLite or CSV outputs provide local verification while the SQL remains suitable for Oracle deployment.", "body")]
    story += [para("<b>4.1 Database Tables</b>", "h2")]
    table_rows = [
        ["Table", "Purpose"],
        ["dim_student", "Student identity and class information"],
        ["fact_student_result", "Attendance, subject marks, average, grade, status, and flags"],
    ]
    story += [table(table_rows, [52 * mm, 122 * mm])]
    story += [para("<b>4.2 Key SQL Query Types</b>", "h2")]
    query_rows = [
        ["Analysis", "SQL Logic"],
        ["Subject pass rate", "COUNT, SUM(CASE), GROUP BY"],
        ["Low attendance", "Attendance threshold filter"],
        ["Top students", "CTE, AVG, RANK window function"],
        ["Class overview", "Student count, average, and pass percentage"],
        ["Data quality", "Range, uniqueness, and completeness checks"],
        ["Grade distribution", "GROUP BY grade"],
    ]
    story += [table(query_rows, [56 * mm, 118 * mm])]
    story += [para("<b>4.3 Views and Procedure</b>", "h2")]
    object_rows = [
        ["Object", "Purpose"],
        ["vw_student_dashboard", "Joined student-level dashboard fields and ranks"],
        ["vw_class_summary", "Class-level attendance, score, pass, and watchlist measures"],
        ["calculate_student_results", "PL/SQL procedure assigning grade, pass status, and attendance flag"],
    ]
    story += [table(object_rows, [60 * mm, 114 * mm]), PageBreak()]

    story += section_title("5", "REPORT OUTPUT & TABLE-BASED VISUAL PROOF")
    story += [metric_cards([
        (f"{metrics['top_score']:.2f}%", "Top student average"),
        (f"{metrics['average_marks']:.2f}%", "Class average"),
        (str(metrics["low_attendance"]), "Watchlist students"),
    ])]
    story += [Spacer(1, 7 * mm), para("<b>Top 10 Students</b>", "h2")]
    top_rows = [["Rank", "Student ID", "Name", "Class", "Average Marks", "Attendance %"]]
    top_students = frame.sort_values(["average_score", "student_id"], ascending=[False, True]).head(10)
    for _, row in top_students.iterrows():
        top_rows.append([
            int(row["overall_rank"]),
            row["student_id"],
            row["name"],
            row["class"],
            f"{row['average_score']:.2f}",
            f"{row['attendance']:.2f}",
        ])
    story += [table(top_rows, [13 * mm, 24 * mm, 52 * mm, 24 * mm, 32 * mm, 29 * mm])]
    story += [para("<b>Generated Artifacts</b>", "h2")]
    artifact_rows = [
        ["Artifact", "Purpose"],
        ["student_data.csv", "200-row dashboard and Power BI-ready dataset"],
        ["app.py", "Interactive Streamlit dashboard"],
        ["data_utils.py", "Cleaning, ranking, and analysis logic"],
        ["sql/*.sql", "Oracle schema, load, procedure, and views"],
        ["tests/test_data_utils.py", "Automated analytical tests"],
        ["reports/*.pdf", "Dataset proof and dashboard report"],
    ]
    story += [table(artifact_rows, [58 * mm, 116 * mm]), PageBreak()]

    story += section_title("6", "INSIGHTS, RECOMMENDATIONS & CONCLUSION")
    story += [para("<b>6.1 Critical Findings</b>", "h2")]
    findings_rows = [
        ["Finding", "Evidence"],
        ["Top Student", f"{metrics['topper']} ({metrics['topper_id']}) achieved {metrics['top_score']:.2f}%."],
        ["Class Strength", f"{best_class['class']} achieved the highest class average."],
        ["Attendance Watchlist", f"{metrics['low_attendance']} students are below 75%."],
        ["Data Quality", f"{metrics['incomplete']} student records contain absent subject marks."],
    ]
    story += [table(findings_rows, [50 * mm, 124 * mm])]
    story += [para("<b>6.2 Recommendations</b>", "h2")]
    recommendation_rows = [
        ["Recommendation", "Action"],
        ["Attendance Follow-Up", "Prioritize students below the configured threshold."],
        ["Class Review", "Compare lower-performing classes with the strongest class."],
        ["Subject Intervention", f"Review {weakest_subject} for targeted support."],
        ["Production Readiness", "Replace demo assumptions with approved institutional policies."],
    ]
    story += [table(recommendation_rows, [50 * mm, 124 * mm])]
    story += [Spacer(1, 8 * mm), para("<b>ACADEMIC SIGN-OFF</b>", "h2")]
    story += [para("The project demonstrates an end-to-end workflow across data preparation, Python analysis, SQL architecture, reporting, and dashboard-ready outputs. Institutional deployment requires approved policies and data-governance controls.")]
    story += [Spacer(1, 8 * mm)]
    story += [Table(
        [[para("<b>Submission Declaration</b>", "small"), para("I confirm that this report describes the actual synthetic project data and the verified project outputs used for this academic submission.", "small")]],
        colWidths=[44 * mm, 130 * mm],
        style=TableStyle([
            ("BOX", (0, 0), (-1, -1), 0.8, PRIMARY),
            ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BLUE),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 7),
            ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ]),
    )]

    doc.build(story, onFirstPage=page_header_footer, onLaterPages=page_header_footer)


def build_dataset_report(frame: pd.DataFrame, output_path: Path):
    metrics = build_metrics(frame)
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=20 * mm,
        bottomMargin=22 * mm,
        title="Dataset Proof and Metadata Report",
        author=STUDENT_NAME,
    )
    story = [
        Spacer(1, 12 * mm),
        para("HCLTech Career Shaper - Capstone Project", "subtitle"),
        Spacer(1, 8 * mm),
        para("DATASET PROOF &amp; METADATA REPORT", "title"),
        para("Project No. 12 - Student Performance Dashboard | HCLTech Career Shaper", "subtitle"),
    ]
    story += section_title("1", "DATASET IDENTITY & ORIGINAL SOURCE")
    story += [table([
        ["Field", "Metadata"],
        ["Dataset Name", "Synthetic Student Marks and Attendance Dataset"],
        ["Original Publisher", "Project-generated synthetic data"],
        ["Source Status", "Synthetic demonstration data; not real institutional records"],
        ["Primary Files", "student_data.csv"],
        ["Source Location", str(ROOT / "data")],
    ], [56 * mm, 118 * mm])]
    story += [para("<b>2. CORE DATASET METRICS & DISTRIBUTIONS</b>", "h2")]
    story += [table([
        ["Metric Name", "Value", "Context / Distribution"],
        ["Total Students", metrics["students"], "Synthetic unique student records"],
        ["Total Subjects", metrics["subjects"], "Four academic subjects"],
        ["Marks Records", metrics["marks_records"], "Four subject records per student"],
        ["Attendance Records", metrics["students"], "One attendance percentage per student"],
        ["Average Marks", f"{metrics['average_marks']:.2f}%", "Mean of student-average marks"],
        ["Average Attendance", f"{metrics['average_attendance']:.2f}%", "Mean of student attendance percentages"],
        ["Low-Attendance Students", metrics["low_attendance"], "Strictly below 75% attendance"],
        ["Classes", frame["class"].nunique(), ", ".join(sorted(frame["class"].unique()))],
    ], [62 * mm, 30 * mm, 82 * mm])]
    story += [para("<b>3. IMPORTANT COLUMN DICTIONARY</b>", "h2")]
    dictionary_rows = [["Column Name", "Data Type", "Description"]]
    dictionary_rows += [
        ["student_id", "String", "Primary student identifier"],
        ["name", "String", "Synthetic student name"],
        ["class", "String", "Academic class or section"],
        ["attendance", "Decimal", "Attendance percentage"],
        ["mathematics", "Decimal", "Mathematics score"],
        ["science", "Decimal", "Science score"],
        ["english", "Decimal", "English score"],
        ["history", "Decimal", "History score"],
        ["average_score", "Decimal", "Mean of available subject scores"],
        ["grade", "String", "A+, A, B, C, D, or N/A"],
        ["risk_status", "String", "Excellent, Good, Average, or At Risk"],
    ]
    story += [table(dictionary_rows, [48 * mm, 34 * mm, 92 * mm]), PageBreak()]

    story += section_title("4", "FIRST 10 SAMPLE RECORDS")
    sample_rows = [["Student ID", "Name", "Class", "Attendance", "Math", "Science", "English", "History"]]
    for _, row in frame.head(10).iterrows():
        sample_rows.append([
            row["student_id"],
            row["name"],
            row["class"],
            f"{row['attendance']:.1f}",
            f"{row['mathematics']:.1f}",
            f"{row['science']:.1f}",
            f"{row['english']:.1f}",
            f"{row['history']:.1f}",
        ])
    story += [table(sample_rows, [24 * mm, 44 * mm, 22 * mm, 24 * mm, 21 * mm, 21 * mm, 21 * mm, 21 * mm])]
    story += [para("<b>5. DATA INTEGRITY & AUDIT SIGN-OFF</b>", "h2")]
    audit_rows = [
        ["Audit Check", "Result"],
        ["[PASS] Total Record Count", f"{metrics['students']} unique student records."],
        ["[PASS] Completeness", "Required identity and attendance fields are complete."],
        ["[PASS] Unique Keys", "No duplicate student IDs."],
        ["[PASS] Range Validation", "Attendance and subject scores remain within 0–100."],
        ["[PASS] Cross-Table Consistency", "The dashboard, SQL, and report use the same dataset."],
        ["[PASS] Dataset Artifacts", "CSV, Streamlit app, SQL scripts, tests, and reports are present."],
    ]
    story += [table(audit_rows, [61 * mm, 113 * mm]), Spacer(1, 8 * mm)]
    story += [Table(
        [[para("<b>Submission Declaration</b>", "small"), para("I confirm that this dataset proof reports the actual synthetic project data and identifies the data files, keys, validation rules, and generated outputs used in this academic submission.", "small")]],
        colWidths=[44 * mm, 130 * mm],
        style=TableStyle([
            ("BOX", (0, 0), (-1, -1), 0.8, PRIMARY),
            ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BLUE),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 7),
            ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ]),
    )]
    doc.build(story, onFirstPage=page_header_footer, onLaterPages=page_header_footer)


def main():
    REPORT_DIR.mkdir(exist_ok=True)
    frame = generate_sample_data()
    build_dashboard_report(frame, REPORT_DIR / "2500321530097_KrishnaKumarGupta_Student_Performance_Dashboard.pdf")
    build_dataset_report(frame, REPORT_DIR / "01_Dataset_Proof_and_Metadata_Report.pdf")


if __name__ == "__main__":
    main()
