from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from data_utils import (
    SUBJECTS,
    correlation_analysis,
    data_quality_report,
    generate_sample_data,
    load_uploaded_file,
    validate_and_clean,
)

st.set_page_config(page_title="EduSight | Student Analytics", page_icon="🎓", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@700;800&display=swap');
:root { --ink:#182238; --muted:#647087; --canvas:#071a3d; --line:#dde4ee; --blue:#2563eb; }
html, body, [class*="css"] { font-family:"DM Sans",sans-serif; }
[data-testid="stAppViewContainer"] { background:var(--canvas); }
[data-testid="stMainBlockContainer"], [data-testid="stMainBlockContainer"] * { color:var(--ink); }
[data-testid="stMainBlockContainer"] h1,
[data-testid="stMainBlockContainer"] h2,
[data-testid="stMainBlockContainer"] h3,
[data-testid="stMainBlockContainer"] h4 { color:#ffffff; }
[data-testid="stMainBlockContainer"] .app-subtitle { color:#cbd5e1; }
[data-testid="stSidebar"] { background:#fff; border-right:1px solid var(--line); }
[data-testid="stSidebar"] * { color:var(--ink)!important; }
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] { color:var(--muted)!important; }
[data-testid="stMainBlockContainer"] { max-width:1380px; padding-top:2rem; }
[data-testid="stMetric"] { background:#fff; border:1px solid var(--line); border-radius:8px; padding:18px; box-shadow:0 5px 18px rgba(24,34,56,.04); }
[data-testid="stMetricLabel"] { color:var(--muted); font-size:10px; font-weight:700; letter-spacing:.05em; text-transform:uppercase; }
[data-testid="stMetricValue"] { color:var(--ink); font-family:"Manrope"; font-size:28px; font-weight:800; }
.app-title { margin:0; color:var(--ink); font-family:"Manrope"; font-size:clamp(30px,3vw,42px); letter-spacing:-.04em; line-height:1.12; }
.app-subtitle { color:var(--muted); font-size:15px; margin:10px 0 26px; }
.section-title { color:var(--ink); font-family:"Manrope"; font-size:19px; margin:28px 0 12px; }
.insight-card { min-height:92px; background:#fff; border:1px solid var(--line); border-top:3px solid var(--blue); padding:15px; }
.insight-card strong { color:var(--ink); font-family:"Manrope"; }
.insight-card span { display:block; color:var(--muted); font-size:12px; margin-top:6px; }
</style>
""", unsafe_allow_html=True)


def initialize_data():
    if "student_data" not in st.session_state:
        st.session_state.student_data = generate_sample_data()
    return st.session_state.student_data


def render_sidebar():
    with st.sidebar:
        st.markdown("## EduSight")
        st.caption("ACADEMIC INTELLIGENCE")
        st.divider()
        st.markdown("### Dataset")
        uploaded = st.file_uploader("Upload CSV or Excel", type=["csv", "xlsx", "xls"])
        if uploaded:
            try:
                cleaned, issues = validate_and_clean(load_uploaded_file(uploaded))
                st.session_state.student_data = cleaned
                st.session_state.data_quality_issues = issues
                st.success(f"Loaded {len(cleaned)} valid records.")
                for issue in issues:
                    st.warning(issue)
            except (ValueError, pd.errors.ParserError, OSError) as error:
                st.error(str(error))
        if st.button("Reset to 200-student demo", use_container_width=True):
            st.session_state.student_data = generate_sample_data()
            st.rerun()
        st.divider()
        st.markdown("### Analysis controls")
        st.session_state.attendance_threshold = st.slider("Attendance threshold", 50, 100, 75)
        st.caption("Demo dataset: 200 student records")


def filter_records(frame):
    st.markdown("#### Refine the cohort")
    columns = st.columns(4)
    selected_class = columns[0].selectbox("Class", ["All", *sorted(frame["class"].unique())])
    selected_grade = columns[1].selectbox("Grade", ["All", *sorted(frame["grade"].unique())])
    selected_status = columns[2].selectbox("Status", ["All", *sorted(frame["risk_status"].unique())])
    search = columns[3].text_input("Search student", placeholder="Name or ID")
    result = frame.copy()
    if selected_class != "All":
        result = result[result["class"] == selected_class]
    if selected_grade != "All":
        result = result[result["grade"] == selected_grade]
    if selected_status != "All":
        result = result[result["risk_status"] == selected_status]
    if search:
        term = search.lower()
        result = result[result["name"].str.lower().str.contains(term, na=False) | result["student_id"].str.lower().str.contains(term, na=False)]
    return result


def render_kpis(frame):
    threshold = st.session_state.attendance_threshold
    metrics = st.columns(4)
    metrics[0].metric("Students", f"{len(frame):,}")
    metrics[1].metric("Average attendance", f"{frame['attendance'].mean():.1f}%")
    metrics[2].metric("Average score", f"{frame['average_score'].mean():.1f}%")
    metrics[3].metric(
        "At risk",
        f"{(frame['risk_status'] == 'At Risk').sum()}",
        delta=f"{(frame['attendance'] < threshold).sum()} below threshold",
        delta_color="inverse",
    )


def render_acceptance_kpis(frame):
    complete = frame[frame["academic_status"].eq("Complete")]
    pass_rate = (complete["pass_status"].eq("Pass").mean() * 100) if not complete.empty else 0
    topper = frame.loc[frame["average_score"].idxmax()]
    columns = st.columns(3)
    columns[0].metric("Pass rate", f"{pass_rate:.1f}%")
    columns[1].metric("Top performer", topper["name"], delta=f"{topper['average_score']:.1f}% average")
    columns[2].metric("Low-attendance flags", int(frame["attendance"].lt(st.session_state.attendance_threshold).sum()))


def render_charts(frame):
    charts = st.columns([1.5, 1])
    attendance = px.histogram(frame, x="attendance", nbins=20, title="Attendance distribution", color_discrete_sequence=["#2563eb"])
    attendance.add_vline(x=st.session_state.attendance_threshold, line_dash="dash", line_color="#d64f61", annotation_text="Threshold")
    attendance.update_layout(paper_bgcolor="white", plot_bgcolor="white", margin=dict(t=55, r=20, b=40, l=40))
    charts[0].plotly_chart(attendance, use_container_width=True)
    grades = frame["grade"].value_counts().reindex(["A+", "A", "B", "C", "D"], fill_value=0)
    grade_chart = px.pie(values=grades.values, names=grades.index, title="Grade distribution", hole=.58, color_discrete_sequence=["#2563eb", "#7898f3", "#16866b", "#d29932", "#d64f61"])
    grade_chart.update_layout(paper_bgcolor="white", margin=dict(t=55, r=20, b=20, l=20))
    charts[1].plotly_chart(grade_chart, use_container_width=True)

    charts = st.columns([1.5, 1])
    means = frame[SUBJECTS].mean().sort_values()
    subject_chart = px.bar(x=means.values, y=[subject.title() for subject in means.index], orientation="h", title="Subject-wise performance", color_discrete_sequence=["#2563eb"])
    subject_chart.update_layout(paper_bgcolor="white", plot_bgcolor="white", xaxis_range=[0, 100], margin=dict(t=55, r=20, b=40, l=70))
    charts[0].plotly_chart(subject_chart, use_container_width=True)
    scatter = px.scatter(frame, x="attendance", y="average_score", color="risk_status", hover_data=["student_id", "name", "class"], title="Attendance vs academic score", color_discrete_map={"Excellent":"#16866b", "Good":"#2563eb", "Average":"#d29932", "At Risk":"#d64f61"})
    scatter.update_layout(paper_bgcolor="white", plot_bgcolor="white", margin=dict(t=55, r=20, b=40, l=45))
    charts[1].plotly_chart(scatter, use_container_width=True)


def render_correlation(frame):
    result = correlation_analysis(frame)
    columns = st.columns([1, 1])
    columns[0].markdown("#### Correlation analysis")
    columns[0].dataframe(result, hide_index=True, use_container_width=True)
    pearson = float(result.loc[result["metric"] == "Average Score", "pearson"].iloc[0])
    spearman = float(result.loc[result["metric"] == "Average Score", "spearman"].iloc[0])
    strength = "strong" if abs(pearson) >= .7 else "moderate" if abs(pearson) >= .4 else "weak"
    direction = "positive" if pearson >= 0 else "negative"
    columns[1].markdown("#### Statistical interpretation")
    columns[1].markdown(f'<div class="insight-card"><strong>{direction.title()} {strength} relationship</strong><span>Pearson r = {pearson:.3f}; Spearman rho = {spearman:.3f}. Attendance and average marks move together in this selection.</span></div>', unsafe_allow_html=True)


def render_records(frame):
    st.markdown("### Student records")
    columns = [
        "student_id",
        "name",
        "class",
        "attendance",
        *SUBJECTS,
        "average_score",
        "grade",
        "overall_rank",
        "class_rank",
        "academic_status",
        "risk_status",
    ]
    st.dataframe(frame[columns].sort_values("average_score", ascending=False), hide_index=True, use_container_width=True, height=420)
    csv = frame.to_csv(index=False).encode()
    st.download_button("Download filtered CSV", csv, "student_analysis.csv", "text/csv", use_container_width=True)


def render_quality_report(frame):
    st.markdown("### Data-quality report")
    issues = st.session_state.get("data_quality_issues", [])
    st.dataframe(data_quality_report(frame, issues), hide_index=True, use_container_width=True)


def main():
    data = initialize_data()
    render_sidebar()
    st.markdown('<h1 class="app-title">Student Performance & Attendance Dashboard</h1>', unsafe_allow_html=True)
    st.markdown('<p class="app-subtitle">Explore attendance patterns, academic results, and their statistical relationship.</p>', unsafe_allow_html=True)
    filtered = filter_records(data)
    if filtered.empty:
        st.warning("No records match your filters.")
        return
    render_kpis(filtered)
    render_acceptance_kpis(filtered)
    st.markdown('<h2 class="section-title">Performance analysis</h2>', unsafe_allow_html=True)
    render_charts(filtered)
    st.markdown('<h2 class="section-title">Statistical relationship</h2>', unsafe_allow_html=True)
    render_correlation(filtered)
    render_records(filtered)
    render_quality_report(filtered)


if __name__ == "__main__":
    main()
