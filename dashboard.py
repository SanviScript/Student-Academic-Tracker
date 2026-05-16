import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(page_title="Student Academic Tracker", layout="wide", page_icon="🎓")

st.markdown("""
<style>
    .metric-card {background:#f8f9fa;border-radius:10px;padding:16px 20px;border:1px solid #e0e0e0;margin-bottom:8px;}
    .metric-val {font-size:28px;font-weight:700;color:#1a1a2e;}
    .metric-label {font-size:12px;color:#666;text-transform:uppercase;letter-spacing:.05em;}
    .metric-sub {font-size:12px;margin-top:4px;}
    .badge-green {background:#EAF3DE;color:#3B6D11;padding:2px 10px;border-radius:12px;font-size:12px;font-weight:500;}
    .badge-amber {background:#FAEEDA;color:#854F0B;padding:2px 10px;border-radius:12px;font-size:12px;font-weight:500;}
    .badge-red {background:#FCEBEB;color:#A32D2D;padding:2px 10px;border-radius:12px;font-size:12px;font-weight:500;}
    .stMetric label {font-size:13px !important;}
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    return pd.read_excel("student_dataset.xlsx")

df = load_data()

st.title("Student Academic Performance Tracker")
st.caption("AY 2024–25 · Power BI-style analytics built with Python & Streamlit")

st.sidebar.header("Filters")
sem_filter = st.sidebar.multiselect("Semester", sorted(df['Semester'].unique()), default=sorted(df['Semester'].unique()))
dept_filter = st.sidebar.multiselect("Department", sorted(df['Department'].unique()), default=sorted(df['Department'].unique()))
att_filter = st.sidebar.multiselect("Attendance Status", df['Attendance Status'].unique(), default=list(df['Attendance Status'].unique()))
risk_filter = st.sidebar.multiselect("Risk Category", df['Risk Category'].unique(), default=list(df['Risk Category'].unique()))
elig_filter = st.sidebar.selectbox("Placement Eligibility", ["All", "Eligible", "Not Eligible"])
search = st.sidebar.text_input("Search student name / roll no")

filtered = df[
    df['Semester'].isin(sem_filter) &
    df['Department'].isin(dept_filter) &
    df['Attendance Status'].isin(att_filter) &
    df['Risk Category'].isin(risk_filter)
]
if elig_filter == "Eligible":
    filtered = filtered[filtered['Placement Eligible'] == 'Yes']
elif elig_filter == "Not Eligible":
    filtered = filtered[filtered['Placement Eligible'] == 'No']
if search:
    filtered = filtered[
        filtered['Name'].str.contains(search, case=False) |
        filtered['Roll No'].str.contains(search, case=False)
    ]

# ── KPI row ────────────────────────────────────────────────────────────────
st.markdown("### Overview")
k1, k2, k3, k4, k5 = st.columns(5)
total = len(filtered)
avg_att = round(filtered['Attendance (%)'].mean(), 1) if total else 0
avg_marks = round(filtered['Avg Internal Marks'].mean(), 1) if total else 0
eligible_count = (filtered['Placement Eligible'] == 'Yes').sum()
at_risk = (filtered['Attendance (%)'] < 60).sum()

k1.metric("Total Students", total)
k2.metric("Avg Attendance", f"{avg_att}%")
k3.metric("Avg Internal Marks", f"{avg_marks}/100")
k4.metric("Placement Eligible", f"{eligible_count} ({round(eligible_count/total*100) if total else 0}%)")
k5.metric("At-Risk Students", at_risk, delta=f"-{at_risk} critical", delta_color="inverse")

st.markdown("---")

# ── Charts row 1 ───────────────────────────────────────────────────────────
col1, col2 = st.columns(2)

with col1:
    st.markdown("#### Attendance Distribution")
    att_counts = filtered['Attendance Status'].value_counts().reset_index()
    att_counts.columns = ['Status', 'Count']
    color_map = {'Safe': '#639922', 'Warning': '#EF9F27', 'Critical': '#E24B4A'}
    fig_donut = px.pie(att_counts, values='Count', names='Status',
                       color='Status', color_discrete_map=color_map, hole=0.6)
    fig_donut.update_traces(textinfo='percent+label', textfont_size=12)
    fig_donut.update_layout(showlegend=True, height=320, margin=dict(t=10, b=10))
    st.plotly_chart(fig_donut, use_container_width=True)

with col2:
    st.markdown("#### Subject-wise Avg Marks")
    subjects = ['Mathematics Marks','Data Structures Marks','DBMS Marks',
                'Operating Systems Marks','Computer Networks Marks']
    subj_avgs = filtered[subjects].mean().round(1).reset_index()
    subj_avgs.columns = ['Subject','Avg Marks']
    subj_avgs['Subject'] = subj_avgs['Subject'].str.replace(' Marks','')
    fig_bar = px.bar(subj_avgs, x='Subject', y='Avg Marks',
                     color='Avg Marks', color_continuous_scale='Blues',
                     text='Avg Marks')
    fig_bar.update_traces(textposition='outside')
    fig_bar.update_layout(height=320, margin=dict(t=10,b=10), coloraxis_showscale=False)
    st.plotly_chart(fig_bar, use_container_width=True)

# ── Charts row 2 ───────────────────────────────────────────────────────────
col3, col4 = st.columns(2)

with col3:
    st.markdown("#### Placement Readiness by Semester")
    elig_sem = filtered.groupby('Semester').apply(
        lambda x: round((x['Placement Eligible']=='Yes').sum() / len(x) * 100, 1)
    ).reset_index()
    elig_sem.columns = ['Semester','Eligibility %']
    fig_sem = px.bar(elig_sem, x='Semester', y='Eligibility %',
                     text='Eligibility %', color='Eligibility %',
                     color_continuous_scale='Greens')
    fig_sem.update_traces(texttemplate='%{text}%', textposition='outside')
    fig_sem.update_layout(height=300, margin=dict(t=10,b=10), coloraxis_showscale=False)
    st.plotly_chart(fig_sem, use_container_width=True)

with col4:
    st.markdown("#### CGPA vs Attendance (scatter)")
    fig_scatter = px.scatter(filtered, x='Attendance (%)', y='CGPA',
                             color='Risk Category',
                             color_discrete_map={'Low Risk':'#639922','Medium Risk':'#EF9F27','High Risk':'#E24B4A'},
                             hover_data=['Name','Roll No','Semester'],
                             opacity=0.7)
    fig_scatter.add_vline(x=75, line_dash='dash', line_color='gray', annotation_text='75% threshold')
    fig_scatter.add_hline(y=7.0, line_dash='dash', line_color='gray', annotation_text='CGPA 7.0')
    fig_scatter.update_layout(height=300, margin=dict(t=10,b=10))
    st.plotly_chart(fig_scatter, use_container_width=True)

# ── Charts row 3 ───────────────────────────────────────────────────────────
col5, col6 = st.columns(2)

with col5:
    st.markdown("#### Risk Category Breakdown by Department")
    risk_dept = filtered.groupby(['Department','Risk Category']).size().reset_index(name='Count')
    fig_risk = px.bar(risk_dept, x='Department', y='Count', color='Risk Category',
                      color_discrete_map={'Low Risk':'#639922','Medium Risk':'#EF9F27','High Risk':'#E24B4A'},
                      barmode='stack')
    fig_risk.update_layout(height=300, margin=dict(t=10,b=10))
    st.plotly_chart(fig_risk, use_container_width=True)

with col6:
    st.markdown("#### Backlog Distribution")
    bl_counts = filtered['Backlogs'].value_counts().sort_index().reset_index()
    bl_counts.columns = ['Backlogs','Students']
    fig_bl = px.bar(bl_counts, x='Backlogs', y='Students',
                    color='Backlogs', color_continuous_scale='Reds', text='Students')
    fig_bl.update_traces(textposition='outside')
    fig_bl.update_layout(height=300, margin=dict(t=10,b=10), coloraxis_showscale=False)
    st.plotly_chart(fig_bl, use_container_width=True)

# ── Student table ───────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(f"#### Student Performance Table — {total} students")

display_cols = ['Roll No','Name','Semester','Department','Attendance (%)','Avg Internal Marks',
                'Backlogs','CGPA','Placement Eligible','Attendance Status','Risk Category']

sort_col = st.selectbox("Sort by", display_cols, index=display_cols.index('CGPA'))
sort_asc = st.checkbox("Ascending", value=False)

table_df = filtered[display_cols].sort_values(sort_col, ascending=sort_asc).reset_index(drop=True)

def color_row(row):
    if row['Risk Category'] == 'High Risk':
        return ['background-color:#fff5f5'] * len(row)
    elif row['Risk Category'] == 'Medium Risk':
        return ['background-color:#fffbf0'] * len(row)
    return [''] * len(row)

st.dataframe(
    table_df.style.apply(color_row, axis=1),
    use_container_width=True,
    height=420
)

csv = table_df.to_csv(index=False).encode('utf-8')
st.download_button("⬇ Download filtered data as CSV", csv, "filtered_students.csv", "text/csv")

# ── Weak students spotlight ─────────────────────────────────────────────────
st.markdown("---")
st.markdown("#### ⚠ Weak Students Spotlight")
weak = filtered[(filtered['Attendance (%)'] < 60) | (filtered['Avg Internal Marks'] < 45) | (filtered['Backlogs'] >= 3)]
weak_cols = ['Roll No','Name','Semester','Attendance (%)','Avg Internal Marks','Backlogs','CGPA','Risk Category']
if len(weak):
    st.error(f"{len(weak)} students need immediate attention")
    st.dataframe(weak[weak_cols].reset_index(drop=True), use_container_width=True)
else:
    st.success("No critically weak students in current filter selection.")
