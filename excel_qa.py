import streamlit as st
import pandas as pd
import sqlite3
import random
import time

DB_FILE = "results.db"
EXCEL_FILE = "C:\\LLMOps\\Aptitude_Test\\questions.xlsx"

# --------------------------
# DB Setup
# --------------------------
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS results
                 (username TEXT, score INTEGER, total INTEGER, 
                  section TEXT, question TEXT, answer TEXT, result TEXT)''')
    conn.commit()
    conn.close()

def save_results_to_db(username, score, total, results):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    for row in results:
        c.execute("INSERT INTO results VALUES (?, ?, ?, ?, ?, ?, ?)", 
                  (username, score, total, row["Section"], row["Question"], row["Your Answer"], row["Result"]))
    conn.commit()
    conn.close()

def has_attempted(username):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM results WHERE username=?", (username,))
    attempted = c.fetchone()[0] > 0
    conn.close()
    return attempted

# --------------------------
# Load Questions from Excel
# --------------------------
@st.cache_data
def load_questions():
    df = pd.read_excel(EXCEL_FILE)
    questions = []
    for _, row in df.iterrows():
        opts = [opt.strip() for opt in row["Options"].split("\n")]
        # remove any "Answer:" prefix in correct answer
        correct = row["Correct Answer"].replace("Answer:", "").strip()
        questions.append({
            "Section": row["Section"],
            "ID": row["#"],
            "Question": row["Question"],
            "Options": opts,
            "Answer": correct
        })
    return questions

# --------------------------
# Main App
# --------------------------
st.set_page_config(page_title="Aptitude Test", layout="centered")
st.title("📝 Aptitude Test")

init_db()

username = st.text_input("Enter your name:")
if username:
    if has_attempted(username):
        st.warning("⚠️ You have already attempted the test. You cannot retake it.")
        st.stop()

    if "questions" not in st.session_state:
        st.session_state.questions = random.sample(load_questions(), len(load_questions()))
    if "submitted" not in st.session_state:
        st.session_state.submitted = False

    # Timer (example: 2 minutes = 120 seconds)
    if "start_time" not in st.session_state:
        st.session_state.start_time = time.time()
    total_time = 120
    elapsed = int(time.time() - st.session_state.start_time)
    remaining = total_time - elapsed

    if remaining > 0 and not st.session_state.submitted:
        mins, secs = divmod(remaining, 60)
        st.warning(f"⏳ Time Remaining: {mins:02d}:{secs:02d}")
    elif not st.session_state.submitted:
        st.error("⏰ Time's up! Auto-submitting...")
        st.session_state.submitted = True

    # Show questions
    if not st.session_state.submitted:
        for i, q in enumerate(st.session_state.questions):
            st.subheader(f"Q{i+1}: {q['Question']}")

            options = ["-- Choose the correct answer --"] + q["Options"]
            st.radio(
                "Select an option:",
                options,
                index=0,
                key=f"q_{i}"
            )
            st.caption(f"Section: {q['Section']}")
            st.write("---")

        if st.button("Submit Test"):
            st.session_state.submitted = True

    # Evaluate
    if st.session_state.submitted:
        score = 0
        results = []
        for i, q in enumerate(st.session_state.questions):
            selected = st.session_state.get(f"q_{i}", "-- Choose the correct answer --")
            correct = q["Answer"]

            if selected == "-- Choose the correct answer --":
                results.append({"Section": q["Section"], "Question": q["Question"], 
                                "Your Answer": "❓ Not Answered", "Result": f"❌ Correct: {correct}"})
            elif selected == correct:
                score += 1
                results.append({"Section": q["Section"], "Question": q["Question"], 
                                "Your Answer": selected, "Result": "✅ Correct"})
            else:
                results.append({"Section": q["Section"], "Question": q["Question"], 
                                "Your Answer": selected, "Result": f"❌ Wrong (Correct: {correct})"})

        st.session_state.score = score
        st.session_state.results = results

        st.success(f"Your Score: {score} / {len(st.session_state.questions)}")
        df = pd.DataFrame(results)
        st.table(df)

        if st.button("Save Results"):
            save_results_to_db(username, score, len(st.session_state.questions), results)
            st.success("✅ Results saved. You cannot attempt again.")
            st.rerun()
