import pandas as pd

from data_utils import SUBJECTS, add_derived_columns, correlation_analysis, generate_sample_data, validate_and_clean


def test_sample_dataset_contains_200_unique_students():
    frame = generate_sample_data()
    assert len(frame) == 200
    assert frame["student_id"].is_unique
    assert frame["attendance"].between(0, 100).all()


def test_absent_mark_is_preserved_and_marked_incomplete():
    source = pd.DataFrame([{
        "student_id": "S1",
        "name": "Student One",
        "class": "8-A",
        "attendance": 80,
        "mathematics": 90,
        "science": "Absent",
        "english": 80,
        "history": 70,
    }])
    cleaned, issues = validate_and_clean(source)
    assert cleaned.loc[0, "absent_subjects"] == 1
    assert cleaned.loc[0, "academic_status"] == "Incomplete"
    assert cleaned.loc[0, "grade"] == "N/A"
    assert cleaned.loc[0, "pass_status"] == "Pending"
    assert issues == []


def test_tied_scores_receive_the_same_rank():
    frame = pd.DataFrame({
        "student_id": ["S1", "S2", "S3"],
        "name": ["A", "B", "C"],
        "class": ["8-A", "8-A", "8-A"],
        "attendance": [90, 90, 90],
        **{subject: [80, 80, 70] for subject in SUBJECTS},
    })
    result = add_derived_columns(frame)
    assert result.loc[0, "overall_rank"] == 1
    assert result.loc[1, "overall_rank"] == 1
    assert result.loc[2, "overall_rank"] == 3


def test_correlation_outputs_are_bounded():
    result = correlation_analysis(generate_sample_data())
    assert result["pearson"].between(-1, 1).all()
    assert result["spearman"].between(-1, 1).all()
