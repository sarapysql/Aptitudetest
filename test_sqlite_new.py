import streamlit as st
import pandas as pd
import random
import time
import sqlite3

# --------------------------
# Step 1: Define Questions
# --------------------------
questions = [
    {"question": "What is the capital of France?", "options": ["Paris", "Berlin", "Madrid", "Rome"], "answer": "Paris"},
    {"question": "Which number is prime?", "options": ["4", "6", "9", "7"], "answer": "7"},
    {"question": "What is 12 * 8?", "options": ["96", "88", "108", "112"], "answer": "96"},
    {"question": "What is the largest planet?", "options": ["Earth", "Mars", "Jupiter", "Venus"], "answer": "Jupiter"},
    {"question": "Who wrote Hamlet?", "options": ["Shakespeare", "Dickens", "Tolstoy", "Homer"], "answer": "Shakespeare"},
]

# --------------------------
# Step 2: DB Setup
# --------------------------
def init_db():
    conn = sqlite3.connect("results.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            score INTEGER,
            total_questions INTEGER,
            question TEXT,
            answer TEXT,
            result TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def save_results_to_db(name, score, total_questions, results):
    conn = sqlite3.connect("results.db")
    cursor = conn.cursor()
    for r in results:
        cursor.execute("""
            INSERT INTO results (name, score, total_questions, question, answer, result)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (name, score, total_questions, r["Question"], r["Your Answer"], r["Result"]))
    conn.commit()
    conn.close()

def fetch_user_results(name):
    conn = sqlite3.connect("results.db")
    df = pd.read_sql_query("SELECT * FROM results WHERE name = ? ORDER BY timestamp DESC", conn, params=(name,))
    conn.close()
    return df

def fetch_all_results():
    conn = sqlite3.connect("results.db")
    df = pd.read_sql_query("SELECT name,sum(score) FROM results GROUP BY name", conn)
    conn.close()
    return df

# Initialize DB
init_db()

# --------------------------
# Step 3: App Config
# --------------------------
st.set_page_config(page_title="Aptitude Test", layout="centered")
st.title("📝 Aptitude Test")

# --------------------------
# Step 4: Ask User Name First
# --------------------------
username = st.text_input("Enter your name to start the test:")

if username:
    user_results = fetch_user_results(username)

    if not user_results.empty:
        st.warning(f"⚠️ {username}, you have already attempted the test. You cannot retake it.")
        st.subheader("📊 Your attempted Results:")
        st.dataframe(user_results)
    else:
        # --------------------------
        # Step 5: Session State Setup
        # --------------------------
        if "questions" not in st.session_state:
            st.session_state.questions = random.sample(questions, len(questions))
        if "start_time" not in st.session_state:
            st.session_state.start_time = time.time()
        if "submitted" not in st.session_state:
            st.session_state.submitted = False
        if "results" not in st.session_state:
            st.session_state.results = None
        if "score" not in st.session_state:
            st.session_state.score = None

        # --------------------------
        # Step 6: Timer (2 mins)
        # --------------------------
        total_time = 120  # seconds
        elapsed = int(time.time() - st.session_state.start_time)
        remaining = total_time - elapsed

        if remaining > 0 and not st.session_state.submitted:
            mins, secs = divmod(remaining, 60)
            st.warning(f"⏳ Time Remaining: {mins:02d}:{secs:02d}")
        elif not st.session_state.submitted:
            st.error("⏰ Time's up! Auto-submitting...")
            st.session_state.submitted = True

        # --------------------------
        # Step 7: Show Questions
        # --------------------------
        if not st.session_state.submitted:
            for i, q in enumerate(st.session_state.questions):
                st.subheader(f"Q{i+1}: {q['question']}")


                options = ["-- Choose the correct answer --"] + q["options"]
                st.radio("Select an option:", options,index=0, key=f"q_{i}")
                st.write("---")

            if st.button("Submit Test"):
                score = 0
                results = []
                for i, q in enumerate(st.session_state.questions):
                    selected = st.session_state.get(f"q_{i}", None)
                    correct = q["answer"]
                    if selected == "-- Choose the correct answer --":
                        results.append({"Question": q["question"], "Your Answer": "❓ Not Answered", "Result": f"❌ Correct: {correct}"})
                    elif selected == correct:
                        score += 1
                        results.append({"Question": q["question"], "Your Answer": selected, "Result": "✅ Correct"})
                    else:
                        results.append({"Question": q["question"], "Your Answer": selected, "Result": f"❌ Wrong (Correct: {correct})"})
                
                st.session_state.score = score
                st.session_state.results = results
                st.session_state.submitted = True

        # --------------------------
        # Step 8: Evaluate & Save Results
        # --------------------------
        if st.session_state.submitted and st.session_state.results is not None:
            st.success(f"Your Score: {st.session_state.score} / {len(st.session_state.questions)}")
            df = pd.DataFrame(st.session_state.results)
            st.table(df)

            if st.button("Save Results"):
                save_results_to_db(username, st.session_state.score, len(st.session_state.questions), st.session_state.results)
                st.success("✅ Results saved to database! You cannot attempt again.")
                st.rerun()  # refresh to enforce no retake

# --------------------------
# Step 9: Admin View
# --------------------------
if st.checkbox("📊 Show All Results (Admin View)"):
    all_results = fetch_all_results()
    st.dataframe(all_results)
