import streamlit as st
import random
import copy
import json

# --- 1. THIS MUST BE THE ABSOLUTE FIRST STREAMLIT COMMAND ---
st.set_page_config(page_title="Cognitive Psychology NPTEL Study App", layout="wide")

# --- 2. DATA LOADING ---
@st.cache_data
def load_questions(filepath="questions.json"):
    """Loads the question database from a JSON file."""
    try:
        with open(filepath, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        st.error(f"⚠️ File not found: '{filepath}'. Please ensure it is in the same folder as this app.")
        return {}
    except json.JSONDecodeError:
        st.error(f"⚠️ Invalid JSON format in '{filepath}'. Please check the file structure.")
        return {}

QUESTIONS_DB = load_questions()

# --- 3. STATE MANAGEMENT ---
if "quiz_active" not in st.session_state:
    st.session_state.quiz_active = False
if "quiz_qs" not in st.session_state:
    st.session_state.quiz_qs = []
if "user_answers" not in st.session_state:
    st.session_state.user_answers = {}
if "submitted" not in st.session_state:
    st.session_state.submitted = False

def start_quiz(questions):
    """Deep copies, shuffles questions, and shuffles options."""
    quiz_qs = copy.deepcopy(questions)
    random.shuffle(quiz_qs)
    for q in quiz_qs:
        random.shuffle(q['options'])
    
    st.session_state.quiz_qs = quiz_qs
    st.session_state.user_answers = {i: None for i in range(len(quiz_qs))}
    st.session_state.quiz_active = True
    st.session_state.submitted = False

def end_quiz():
    st.session_state.quiz_active = False

# --- 4. UI LAYOUT ---
st.title("🧠 Cognitive Psychology NPTEL Assignments")

# Stop execution if data didn't load
if not QUESTIONS_DB:
    st.stop()

# Sidebar Navigation
mode = st.sidebar.radio("Choose a Mode:", ["📖 Study Mode", "📝 Practice (Weekly)", "🔥 Practice (All Weeks)"])

# --- 5. STUDY MODE ---
if mode == "📖 Study Mode":
    st.header("Study Mode")
    st.write("Review the questions and correct answers without any pressure.")
    
    selected_week = st.selectbox("Select a Week to Study:", list(QUESTIONS_DB.keys()))
    
    st.divider()
    for i, q_data in enumerate(QUESTIONS_DB[selected_week]):
        st.subheader(f"Q{i+1}: {q_data['question']}")
        for opt in q_data['options']:
            st.write(f"- {opt}")
        st.success(f"**Answer:** {q_data['answer']}")

# --- 6. PRACTICE (WEEKLY) ---
elif mode == "📝 Practice (Weekly)":
    st.header("Practice Mode (Weekly)")
    st.write("Test yourself on a specific week. Questions and options are shuffled!")
    
    selected_week = st.selectbox("Select a Week to Practice:", list(QUESTIONS_DB.keys()))
    
    if st.button(f"Start Quiz for {selected_week}"):
        start_quiz(QUESTIONS_DB[selected_week])

# --- 7. PRACTICE (ALL WEEKS) ---
elif mode == "🔥 Practice (All Weeks)":
    st.header("Comprehensive Practice (All Weeks)")
    st.write("Test yourself on everything! All questions and options are shuffled.")
    
    if st.button("Start Mega Quiz"):
        all_questions = []
        for week_qs in QUESTIONS_DB.values():
            all_questions.extend(week_qs)
        start_quiz(all_questions)

# --- 8. QUIZ RENDERING LOGIC ---
if st.session_state.quiz_active and mode in ["📝 Practice (Weekly)", "🔥 Practice (All Weeks)"]:
    st.divider()
    
    # Display all shuffled questions
    for i, q in enumerate(st.session_state.quiz_qs):
        st.subheader(f"Q{i+1}: {q['question']}")
        
        # Capture user input
        st.session_state.user_answers[i] = st.radio(
            "Select an option:", 
            q['options'], 
            key=f"q_{i}", 
            index=None 
        )
        st.write("") # Spacer
    
    st.divider()
    
    # Submit and Grading
    if not st.session_state.submitted:
        if st.button("Submit Answers"):
            st.session_state.submitted = True
            st.rerun()
            
    if st.session_state.submitted:
        score = 0
        total = len(st.session_state.quiz_qs)
        
        for i, q in enumerate(st.session_state.quiz_qs):
            user_ans = st.session_state.user_answers[i]
            correct_ans = q['answer']
            
            if user_ans == correct_ans:
                score += 1
                st.success(f"**Q{i+1}: Correct!** You chose: {user_ans}")
            else:
                st.error(f"**Q{i+1}: Incorrect.** You chose: {user_ans} | Correct Answer: {correct_ans}")
                
        st.metric(label="Final Score", value=f"{score} / {total}")
        
        if st.button("Reset Quiz"):
            end_quiz()
            st.rerun()