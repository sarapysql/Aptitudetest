import streamlit as st
import pandas as pd

# --------------------------
# Step 1: Define Questions
# --------------------------
questions = [
    {
        "question": "What is the capital of France?",
        "options": ["Paris", "Berlin", "Madrid", "Rome"],
        "answer": "Paris"
    },
    {
        "question": "Which number is prime?",
        "options": ["4", "6", "9", "7"],
        "answer": "7"
    },
    {
        "question": "What is 12 * 8?",
        "options": ["96", "88", "108", "112"],
        "answer": "96"
    },
]

# --------------------------
# Step 2: Streamlit UI
# --------------------------
st.set_page_config(page_title="Aptitude Test App", layout="centered")
st.title("📝 Aptitude Test")
st.write("Answer the following questions:")

user_answers = {}

# Loop through each question
for i, q in enumerate(questions):
    st.subheader(f"Q{i+1}: {q['question']}")
    user_answers[i] = st.radio(
        "Select an option:",
        q["options"],
        key=f"q_{i}"
    )
    st.write("---")

# --------------------------
# Step 3: Evaluate Results
# --------------------------
if st.button("Submit Test"):
    score = 0
    results = []

    for i, q in enumerate(questions):
        correct = q["answer"]
        selected = user_answers[i]

        if selected == correct:
            score += 1
            results.append({"Question": q["question"], "Your Answer": selected, "Result": "✅ Correct"})
        else:
            results.append({"Question": q["question"], "Your Answer": selected, "Result": f"❌ Wrong (Correct: {correct})"})

    st.success(f"Your Score: {score} / {len(questions)}")

    df = pd.DataFrame(results)
    st.table(df)

    # --------------------------
    # Step 4: Store Results
    # --------------------------
    # Save results to CSV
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
