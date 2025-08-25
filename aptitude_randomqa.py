import streamlit as st
import pandas as pd
import random
import time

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
# Step 2: App Config
# --------------------------
st.set_page_config(page_title="Aptitude Test", layout="centered")
st.title("📝 Aptitude Test")

# Initialize session state
if "questions" not in st.session_state:
    st.session_state.questions = random.sample(questions, len(questions))  # shuffle
if "start_time" not in st.session_state:
    st.session_state.start_time = time.time()
if "submitted" not in st.session_state:
    st.session_state.submitted = False

# --------------------------
# Step 3: Timer (2 minutes)
# --------------------------
total_time = 120  # seconds
elapsed = int(time.time() - st.session_state.start_time)
remaining = total_time - elapsed

if remaining > 0:
    mins, secs = divmod(remaining, 60)
    st.warning(f"⏳ Time Remaining: {mins:02d}:{secs:02d}")
else:
    st.error("⏰ Time's up! Auto-submitting...")
    st.session_state.submitted = True

# --------------------------
# Step 4: Show Questions
# --------------------------
user_answers = {}

if not st.session_state.submitted:
    for i, q in enumerate(st.session_state.questions):
        st.subheader(f"Q{i+1}: {q['question']}")
        user_answers[i] = st.radio(
            "Select an option:",
            q["options"],
            key=f"q_{i}"
        )
        st.write("---")

    if st.button("Submit Test"):
        st.session_state.submitted = True

# --------------------------
# Step 5: Evaluate Results
# --------------------------
if st.session_state.submitted:
    score = 0
    results = []

    for i, q in enumerate(st.session_state.questions):
        selected = st.session_state.get(f"q_{i}", None)
        correct = q["answer"]
        if selected == correct:
            score += 1
            results.append({"Question": q["question"], "Your Answer": selected, "Result": "✅ Correct"})
        else:
            results.append({"Question": q["question"], "Your Answer": selected, "Result": f"❌ Wrong (Correct: {correct})"})

    st.success(f"Your Score: {score} / {len(st.session_state.questions)}")
    df = pd.DataFrame(results)
    st.table(df)

    # Save results
    username = st.text_input("Enter your name to save results:")
    if username and st.button("Save Results"):
        df.insert(0, "Name", username)
        df.insert(1, "Score", score)
        try:
            existing = pd.read_csv("results.csv")
            final_df = pd.concat([existing, df], ignore_index=True)
        except FileNotFoundError:
            final_df = df
        final_df.to_csv("results.csv", index=False)
        st.success("✅ Results saved successfully!")
