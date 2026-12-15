from __future__ import annotations

import numpy as np
import pandas as pd

SUBJECTS = ["mathematics", "science", "english", "history"]
REQUIRED_COLUMNS = {"student_id", "name", "class", "attendance", *SUBJECTS}


def generate_sample_data(rows: int = 200, seed: int = 2025) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    first_names = ["Aarav", "Aditi", "Arjun", "Ananya", "Vihaan", "Ishita", "Reyansh", "Myra", "Kabir", "Saanvi", "Dhruv", "Kiara"]
    last_names = ["Sharma", "Patel", "Singh", "Gupta", "Mehta", "Iyer", "Kapoor", "Rao", "Nair", "Joshi", "Verma", "Das"]
    classes = ["8-A", "8-B", "9-A", "9-B", "10-A", "10-B"]
    ability = rng.normal(76, 10, rows).clip(45, 96)
    attendance = rng.normal(87, 9, rows).clip(55, 100)
    scores = np.column_stack([
        np.clip(ability + rng.normal(0, 8, rows) + (3 if subject == "mathematics" else 0), 35, 100)
        for subject in SUBJECTS
    ])
    frame = pd.DataFrame({
        "student_id": [f"ST{number:04d}" for number in range(1, rows + 1)],
        "name": [f"{first_names[index % len(first_names)]} {last_names[(index * 5) % len(last_names)]}" for index in range(rows)],
        "class": [classes[index % len(classes)] for index in range(rows)],
        "attendance": attendance.round(1),
        **{column: scores[:, index].round(1) for index, column in enumerate(SUBJECTS)},
    })
    return add_derived_columns(frame)


def add_derived_columns(frame: pd.DataFrame) -> pd.DataFrame:
    result = frame.copy()
    result["absent_subjects"] = result[SUBJECTS].isna().sum(axis=1)
    result["average_score"] = result[SUBJECTS].mean(axis=1).round(1)
    result["academic_status"] = np.where(result["absent_subjects"] > 0, "Incomplete", "Complete")
    result["pass_status"] = np.where(
        result["academic_status"].eq("Incomplete"),
        "Pending",
        np.where(result["average_score"] >= 40, "Pass", "Fail"),
    )
    result["grade"] = pd.cut(
        result["average_score"],
        bins=[-np.inf, 60, 70, 80, 90, np.inf],
        labels=["D", "C", "B", "A", "A+"],
        right=False,
    ).astype(str)
    result.loc[result["academic_status"].eq("Incomplete"), "grade"] = "N/A"
    result["overall_rank"] = result["average_score"].rank(method="min", ascending=False).astype("Int64")
    result["class_rank"] = result.groupby("class", dropna=False)["average_score"].rank(
        method="min", ascending=False
    ).astype("Int64")
    result["low_attendance_flag"] = np.where(result["attendance"] < 75, "Y", "N")
    result["risk_status"] = np.where(
        (result["attendance"] < 75) | (result["average_score"] < 60),
        "At Risk",
        np.where(
            (result["attendance"] >= 90) & (result["average_score"] >= 90),
            "Excellent",
            np.where(result["average_score"] >= 75, "Good", "Average"),
        ),
    )
    return result


def validate_and_clean(data: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    issues = []
    frame = data.copy()
    frame.columns = [str(column).strip().lower().replace(" ", "_") for column in frame.columns]
    missing = sorted(REQUIRED_COLUMNS - set(frame.columns))
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")
    frame = frame.loc[:, sorted(REQUIRED_COLUMNS)].copy()
    for column in ["student_id", "name", "class"]:
        frame[column] = frame[column].astype("string").str.strip()
    frame["attendance"] = pd.to_numeric(frame["attendance"], errors="coerce")
    for column in SUBJECTS:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    invalid = frame[["student_id", "name", "class", "attendance"]].isna().any(axis=1)
    if invalid.any():
        issues.append(f"Removed {int(invalid.sum())} row(s) with missing identity or attendance values.")
        frame = frame.loc[~invalid]
    all_subjects_absent = frame[SUBJECTS].isna().all(axis=1)
    if all_subjects_absent.any():
        issues.append(f"Removed {int(all_subjects_absent.sum())} row(s) with all subject marks absent.")
        frame = frame.loc[~all_subjects_absent]
    out_of_range = (
        frame["attendance"].between(0, 100).eq(False)
        | frame[SUBJECTS].lt(0).any(axis=1)
        | frame[SUBJECTS].gt(100).any(axis=1)
    )
    if out_of_range.any():
        issues.append(f"Removed {int(out_of_range.sum())} row(s) with values outside 0–100.")
        frame = frame.loc[~out_of_range]
    duplicates = frame["student_id"].duplicated(keep="first")
    if duplicates.any():
        issues.append(f"Removed {int(duplicates.sum())} duplicate student ID(s).")
        frame = frame.loc[~duplicates]
    if frame.empty:
        raise ValueError("No valid student records remain after cleaning.")
    return add_derived_columns(frame.reset_index(drop=True)), issues


def data_quality_report(frame: pd.DataFrame, issues: list[str]) -> pd.DataFrame:
    """Return a concise, auditable quality summary for the dashboard."""
    return pd.DataFrame(
        [
            {"check": "Valid student records", "result": len(frame), "status": "Passed"},
            {
                "check": "Duplicate student IDs",
                "result": int(frame["student_id"].duplicated().sum()),
                "status": "Passed" if frame["student_id"].is_unique else "Review",
            },
            {
                "check": "Attendance outside 0–100",
                "result": int((~frame["attendance"].between(0, 100)).sum()),
                "status": "Passed",
            },
            {
                "check": "Students with absent subject marks",
                "result": int(frame["absent_subjects"].gt(0).sum()),
                "status": "Review" if frame["absent_subjects"].gt(0).any() else "Passed",
            },
            {
                "check": "Cleaning actions",
                "result": len(issues),
                "status": "Review" if issues else "Passed",
            },
        ]
    )


def load_uploaded_file(uploaded_file) -> pd.DataFrame:
    name = uploaded_file.name.lower()
    if name.endswith(".csv"):
        return pd.read_csv(uploaded_file)
    if name.endswith((".xlsx", ".xls")):
        return pd.read_excel(uploaded_file)
    raise ValueError("Upload a CSV or Excel (.xlsx/.xls) file.")


def correlation_analysis(frame: pd.DataFrame) -> pd.DataFrame:
    ranked = frame[["attendance", "average_score", *SUBJECTS]].rank()
    metrics = ["Average Score", *[subject.title() for subject in SUBJECTS]]
    columns = ["average_score", *SUBJECTS]
    return pd.DataFrame({
        "metric": metrics,
        "pearson": [frame["attendance"].corr(frame[column]) for column in columns],
        "spearman": [ranked["attendance"].corr(ranked[column]) for column in columns],
    }).round(3)
