import streamlit as st
import pandas as pd
import numpy as np
import os

st.set_page_config(page_title="AI Fitness Coach", layout="wide")

# ---------------- UI STYLE ---------------- #
st.markdown("""
<style>
body {
    background: linear-gradient(135deg, #020617, #0f172a);
}
.title {
    text-align:center;
    font-size:48px;
    font-weight:800;
    color:#00f5ff;
}
.card {
    background: rgba(255,255,255,0.05);
    padding:20px;
    border-radius:20px;
    margin-bottom:20px;
}
.metric {
    background:#141e30;
    padding:20px;
    border-radius:15px;
    text-align:center;
    color:#00ffcc;
    font-size:20px;
}
.section {
    font-size:26px;
    color:#00f5ff;
    margin-top:20px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- LOGIN ---------------- #
if "login" not in st.session_state:
    st.session_state.login = False

if not st.session_state.login:
    st.markdown('<div class="title">🔐 Fitness Login</div>', unsafe_allow_html=True)

    user = st.text_input("Username")
    pwd = st.text_input("Password", type="password")

    if st.button("Login"):
        if user and pwd:
            st.session_state.login = True
            st.rerun()

# ---------------- MAIN ---------------- #
else:

    st.markdown('<div class="title">💪 AI Fitness Coach</div>', unsafe_allow_html=True)

    workout_df = pd.read_csv("Final_data.csv")
    nutrition_df = pd.read_csv("nutrients_csvfile.csv")

    # CLEAN DATA
    nutrition_df = nutrition_df.replace('t', np.nan)
    for col in ['Calories','Protein','Fat','Carbs']:
        nutrition_df[col] = pd.to_numeric(nutrition_df[col], errors='coerce')
    nutrition_df = nutrition_df.dropna()

    # ---------------- INPUT ---------------- #
    st.markdown('<div class="card">', unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    age = col1.number_input("Age", 10, 60, 22)
    weight = col2.number_input("Weight (kg)", 40.0, 150.0, 70.0)
    height = col3.number_input("Height (cm)", 140.0, 210.0, 170.0)

    goal = st.selectbox("Goal", ["Weight Loss", "Muscle Gain", "Maintenance"])

    user_type = st.selectbox("User Type", ["General User", "Athlete"])

    sport = None
    level = None

    if user_type == "Athlete":
        sport = st.selectbox("Sport", [
            "Cricket","Football","Basketball","Tennis","Badminton",
            "Hockey","Kabaddi","Kho Kho","Swimming"
        ])
        level = st.selectbox("Level", ["Beginner","Intermediate","Advanced"])

    generate = st.button("🚀 Generate Plan")

    st.markdown('</div>', unsafe_allow_html=True)

# ---------------- HISTORY ---------------- #
def save_history(data):
    file = "user_history.csv"
    if os.path.exists(file):
        df = pd.read_csv(file)
        df = pd.concat([df, pd.DataFrame([data])])
    else:
        df = pd.DataFrame([data])
    df.to_csv(file, index=False)

def load_history():
    if os.path.exists("user_history.csv"):
        return pd.read_csv("user_history.csv")
    return pd.DataFrame()

# ---------------- LOGIC ---------------- #
def calories_calc(weight, goal):
    base = weight * 30
    if goal == "Weight Loss":
        return base - 400
    elif goal == "Muscle Gain":
        return base + 400
    return base

def protein_calc(weight):
    return round(weight * 1.6)

def workout_plan():
    return pd.DataFrame({
        "Day":["Mon","Tue","Wed","Thu","Fri","Sat","Sun"],
        "Workout":[
            "Chest + Triceps",
            "Back + Biceps",
            "Legs",
            "Shoulders",
            "Core",
            "Full Body",
            "Rest"
        ],
        "Sets":["4"]*7,
        "Reps":["8-12"]*7
    })

def athlete_plan(sport, level):
    base = {
        "Cricket":["Sprint","Agility","Core"],
        "Football":["Speed","Leg Strength","Endurance"],
        "Basketball":["Jump","Explosive Power"],
        "Swimming":["Upper Body","Core"]
    }

    ex = base.get(sport, ["General Training"])

    if level == "Advanced":
        ex += ["Power Lifting"]
    elif level == "Intermediate":
        ex += ["Strength Training"]
    else:
        ex += ["Basic Training"]

    return ex

def smart_diet(df, calories, protein):
    df = df.sort_values(by="Protein", ascending=False)
    items = df.head(30).to_dict('records')

    days = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]
    diet = []

    for i, d in enumerate(days):
        diet.append([
            d,
            items[(i*4)%len(items)]['Food'],
            items[(i*4+1)%len(items)]['Food'],
            items[(i*4+2)%len(items)]['Food'],
            items[(i*4+3)%len(items)]['Food'],
            int(calories),
            int(protein)
        ])

    return pd.DataFrame(diet, columns=[
        "Day","Morning","Afternoon","Evening","Night","Calories","Protein"
    ])

# ---------------- OUTPUT ---------------- #
if st.session_state.login and generate:

    bmi = weight / ((height/100)**2)
    calories = calories_calc(weight, goal)
    protein = protein_calc(weight)

    # SAVE HISTORY
    save_history({
        "Age":age,
        "Weight":weight,
        "Height":height,
        "BMI":round(bmi,2),
        "Goal":goal
    })

    # METRICS
    c1,c2,c3 = st.columns(3)
    c1.markdown(f'<div class="metric">BMI<br>{round(bmi,2)}</div>', unsafe_allow_html=True)
    c2.markdown(f'<div class="metric">Calories<br>{int(calories)}</div>', unsafe_allow_html=True)
    c3.markdown(f'<div class="metric">Protein<br>{protein}g</div>', unsafe_allow_html=True)

    # WORKOUT
    st.markdown('<div class="section">🏋️ Workout Plan</div>', unsafe_allow_html=True)

    if user_type == "Athlete":
        st.write(athlete_plan(sport, level))
    else:
        st.dataframe(workout_plan(), use_container_width=True)

    # DIET
    st.markdown('<div class="section">🍎 Weekly Diet</div>', unsafe_allow_html=True)
    st.dataframe(smart_diet(nutrition_df, calories, protein), use_container_width=True)

    # PROTEIN TRACKER
    st.markdown('<div class="section">💪 Protein Tracker</div>', unsafe_allow_html=True)
    st.progress(1.0)
    st.write(f"Daily Target: {protein}g")

    # HISTORY DISPLAY
    st.markdown('<div class="section">📜 User History</div>', unsafe_allow_html=True)
    st.dataframe(load_history(), use_container_width=True)