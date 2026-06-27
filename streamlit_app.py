import streamlit as st
import plotly.graph_objects as go
import sqlite3
import pandas as pd
from datetime import datetime

# ------------------------------
# PAGE CONFIG
# ------------------------------
st.set_page_config(
    page_title="VentureLens",
    page_icon="🚀",
    layout="wide"
)

# ------------------------------
# SQLITE DATABASE SETUP (Analytics Layer)
# ------------------------------
def init_db():
    conn = sqlite3.connect("campus_startups.db")
    c = conn.cursor()
    # Create table to log every evaluated idea
    c.execute("""
        CREATE TABLE IF NOT EXISTS evaluations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            startup_name TEXT,
            problem TEXT,
            audience TEXT,
            industry TEXT,
            stage TEXT,
            problem_score INTEGER,
            market_score INTEGER,
            feasibility_score INTEGER,
            innovation_score INTEGER,
            overall_score REAL,
            timestamp TEXT
        )
    """)
    conn.commit()
    conn.close()

def save_evaluation(name, prob, aud, ind, stg, p_sc, m_sc, f_sc, i_sc, ov_sc):
    conn = sqlite3.connect("campus_startups.db")
    c = conn.cursor()
    c.execute("""
        INSERT INTO evaluations 
        (startup_name, problem, audience, industry, stage, problem_score, market_score, feasibility_score, innovation_score, overall_score, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (name, prob, aud, ind, stg, p_sc, m_sc, f_sc, i_sc, ov_sc, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()

# Initialize database
init_db()

# ------------------------------
# SIDEBAR
# ------------------------------
with st.sidebar:
    st.title("🚀 VentureLens")
    st.markdown("### Campus Innovation & Validation Engine")

    st.info(
        """
        **Designed for E-Cell 0-to-1 Vertical:**
        
        ✔ **PM Framework:** Problem-First Discovery
        
        ✔ **Data Persistence:** SQLite Engine
        
        ✔ **Analytics:** Real-time Campus Trends
        """
    )
    
# ------------------------------
# HEADER
# ------------------------------
st.title("🚀 VentureLens:Validator")
st.caption("A Product Management & Analytics tool built to map, score, and track campus problem statements.")
st.markdown("---")

# ------------------------------
# INPUT SECTION
# ------------------------------
left, right = st.columns([2,1])

with left:
    startup_name = st.text_input(
        "Project / Idea Name",
        placeholder="Example: R-Landry (Tech-enabled campus laundry tracking)"
    )

    problem = st.text_area(
        "Campus Problem Statement Being Solved",
        height=120,
        placeholder="What specific friction point on campus are you addressing?..."
    )

    audience = st.text_input(
        "Primary User Persona (Target Audience)",
        placeholder="IITR UG Students / Mess Staff / Professors"
    )

with right:
    industry = st.selectbox(
        "Domain Focus",
        ["Campus Logistics", "EdTech", "FoodTech / Mess", "Productivity / Clubs", "FinTech", "AI Services", "Other"]
    )

    stage = st.selectbox(
        "Validation Stage",
        ["0-to-1 (Raw Idea)", "Problem Validated", "MVP Built", "Early Traction"]
    )

st.markdown("---")

# ------------------------------
# METRICS (PM Framework Sliders)
# ------------------------------
st.header("📊 Product Management Evaluation Matrix")
st.caption("Rate the idea based on foundational 0-to-1 PM principles.")

c1, c2 = st.columns(2)

with c1:
    problem_score = st.slider("🔥 Problem Severity (Is it a 'must-have' or 'nice-to-have'?)", 0, 10, 5)
    market_score = st.slider("💰 Market Potential (Total Addressable Campus Users)", 0, 10, 5)

with c2:
    feasibility_score = st.slider("⚙ Tech/Operational Feasibility (Can a student team build this in a month?)", 0, 10, 5)
    innovation_score = st.slider("💡 Defensibility/Innovation (Vs. current campus alternatives)", 0, 10, 5)

st.markdown("---")

# ------------------------------
# EXECUTE EVALUATION & SAVE TO DB
# ------------------------------
# Use session state to persist evaluation UI results when the script reruns
if 'evaluated' not in st.session_state:
    st.session_state.evaluated = False

if st.button("🚀 Evaluate and Log to Database", use_container_width=True):
    if not startup_name or not problem:
        st.error("Please enter a Name and Problem Statement before evaluating.")
    else:
        score = round((problem_score + market_score + feasibility_score + innovation_score) / 4, 1)
        
        # SAVE DATA POINT VIA SQL PIPELINE
        save_evaluation(startup_name, problem, audience, industry, stage, problem_score, market_score, feasibility_score, innovation_score, score)
        
        st.session_state.evaluated = True
        st.session_state.current_data = {
            "name": startup_name, "ind": industry, "stg": stage, "aud": audience, "prob": problem,
            "p_sc": problem_score, "m_sc": market_score, "f_sc": feasibility_score, "i_sc": innovation_score, "score": score
        }

if st.session_state.evaluated:
    d = st.session_state.current_data
    st.success("Evaluation Saved and Logged Successfully to Database!")

    # Display Results & Charts
    st.header(f"📋 Validation Report: {d['name']}")
    col_a, col_b = st.columns([1, 1])
    
    with col_a:
        st.write(f"**Domain:** {d['ind']} | **Stage:** {d['stg']}")
        st.write(f"**Target Persona:** {d['aud']}")
        st.write(f"**Core Problem Canvas:** {d['prob']}")
        
        st.metric("⭐ Overall Startup Score", f"{d['score']}/10")
        st.progress(d['score'] / 10)
    
    with col_b:
        # Radar Chart
        categories = ["Problem", "Market", "Feasibility", "Innovation", "Problem"]
        values = [d['p_sc'], d['m_sc'], d['f_sc'], d['i_sc'], d['p_sc']]
        fig = go.Figure(data=go.Scatterpolar(r=values, theta=categories, fill="toself", name="Score"))
        fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 10])), height=320, margin=dict(l=20, r=20, t=20, b=20))
        st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# ------------------------------
# 🧠 NEW SECTION: DATA ANALYTICS & SQL DASHBOARD
# ------------------------------
st.header("📊 E-Cell Pipeline Analytics (SQL Backend Interface)")
st.markdown("This section simulates real-time data pulling from an analytical warehouse using **SQL commands** over student-submitted proposals.")

conn = sqlite3.connect("campus_startups.db")

# Query 1: Read full pipeline data using pandas + SQL
df_all = pd.read_sql_query("SELECT * FROM evaluations ORDER BY id DESC", conn)

if df_all.empty:
    st.info("No data logged in database yet. Fill out the application above and click evaluate to seed the SQL engine!")
else:
    # SQL QUERY 2: Calculate higher-level aggregator metrics
    metrics_query = """
        SELECT 
            COUNT(*) as total_ideas,
            AVG(overall_score) as avg_score,
            AVG(problem_score) as avg_prob
        FROM evaluations
    """
    df_metrics = pd.read_sql_query(metrics_query, conn)
    
    m1, m2, m3 = st.columns(3)
    m1.metric("Total Tracked Ideas in DB", int(df_metrics['total_ideas'].iloc[0]))
    m2.metric("Average Campus Idea Health Index", f"{round(df_metrics['avg_score'].iloc[0], 2)}/10")
    m3.metric("Avg Problem Severity Score", f"{round(df_metrics['avg_prob'].iloc[0], 2)}/10")
    
    # SQL QUERY 3: Find most critical domains being focused on campus
    st.subheader("💡 Top Problem Domains Identified by SQL Aggregation")
    domain_query = """
        SELECT industry as Domain, COUNT(*) as Idea_Count, AVG(overall_score) as Avg_Feasibility
        FROM evaluations 
        GROUP BY industry 
        ORDER BY Idea_Count DESC
    """
    df_domains = pd.read_sql_query(domain_query, conn)
    st.dataframe(df_domains, use_container_width=True)
    
    # Toggle to view raw analytical warehouse table
    with st.expander("👁️ View Live Back-End SQL Database Log Table"):
        st.dataframe(df_all)

conn.close()