import streamlit as st
from pypdf import PdfReader
from LLM import ask_ai
from coach import analyze_profile, generate_question, evaluate_answers

st.title("AI-Interview Coach")

# To define PDF reading function
def read_pdf(file):
    reader = PdfReader(file)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text


# To allow user to upload resume
resume_file = st.file_uploader("Upload your resume(PDF)", type=["pdf"])

# To allow users to paste the job description
job_description = st.text_area("Paste the JD", height=200)

# To process the resume
resume_text = ""

if resume_file:
    resume_text = read_pdf(resume_file)

    if resume_text.strip() == "":
        st.error("Resume is empty or could not be read. Try another file.")
    else:
        st.success("Uploaded!!")
        with st.expander("See extracted text"):
            st.text(resume_text)


# To analyse resume and job description
if resume_file and resume_text.strip():
    if st.button("Analyze my profile"):
        if job_description.strip() == "":
            st.warning("Please paste the job description before analyzing.")
        else:
            with st.spinner("Analyzing profile..."):
                st.session_state.pop("questions", None)
                st.session_state.pop("interview_started", None)
                st.session_state.resume_text = resume_text
                st.session_state.job_description = job_description
                st.session_state.Analysis = analyze_profile(
                    resume_text, job_description
                )


# To analyse resume using LLM
if resume_file and resume_text.strip() and job_description.strip():
    if st.button("Analyze Resume"):
        prompt = f"""
        You are an expert interview coach. Analyze the candidate's resume
        against the job description.

        Resume:
        {resume_text}

        Job Description:
        {job_description}

        Provide:
        1. A short summary of the candidate
        2. Key skills found in the resume
        3. Skills required by the job description
        4. Matching skills
        5. Missing skills
        6. Overall suitability for the job role
        7. Areas to prepare for the interview
        """
        analysis = ask_ai(prompt)
        st.subheader("Resume analysis")
        st.write(analysis)


# To display profile analysis
if "Analysis" in st.session_state:
    a = st.session_state.Analysis

    st.header(f"Profile Analysis: {a.get('role', 'Role')}")
    st.metric("Match score", f"{a.get('Match score', 0)}%")
    st.write(a.get("Summary", ""))

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Matching skills")
        for skill in a.get("matching_skills", []):
            st.write("-", skill)

    with col2:
        st.subheader("Missing skills")
        for skill in a.get("missing_skills", []):
            st.write("-", skill)

    with st.expander("View full JSON response"):
        st.json(a)


# To generate interview questions
if "Analysis" in st.session_state:
    st.divider()
    st.header("Interview questions")

    num = st.slider("How many questions", 3, 10, 5)

    if st.button("Generate questions"):
        with st.spinner("Generating questions..."):
            result = generate_question(
                st.session_state.Analysis,
                st.session_state.resume_text,
                st.session_state.job_description,
                num
            )

            questions = (
                result if isinstance(result, list)
                else result.get("questions", [])
            )

            if questions:
                st.session_state.questions = questions
                st.session_state.interview_started = False
                st.success(
                    f"{len(questions)} questions generated. "
                    "Click Start Interview to begin."
                )
            else:
                st.error("No questions were generated. Please try again.")


# To start the interview
if st.session_state.get("questions"):
    if not st.session_state.get("interview_started", False):
        if st.button("Start Interview"):
            st.session_state.pop("evaluations", None)
            st.session_state.pop("report", None)
            st.session_state.interview_started = True
            st.session_state.current_q = 0
            st.session_state.answers = []

            first_question = st.session_state.questions[0].get(
                "question", ""
            )

            st.session_state.messages = [
                {
                    "role": "assistant",
                    "content": f"**Q1.** {first_question}"
                }
            ]
            st.rerun()


# Interview flow
if (
    st.session_state.get("questions")
    and st.session_state.get("interview_started", False)
):
    st.divider()
    st.header("Interview")

    questions = st.session_state.questions
    current = st.session_state.current_q
    total = len(questions)

    if total > 0:
        st.progress(
            current / total,
            text=f"Answered {current} of {total}"
        )

        # Display conversation
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        # Collect and evaluate candidate answers
        if current < total:
            answer = st.chat_input("Type your answer:")

            if answer:
                q = questions[current]

                st.session_state.messages.append({
                    "role": "user",
                    "content": answer
                })

                st.session_state.answers.append({
                    "question": q.get("question"),
                    "type": q.get("type"),
                    "skill": q.get("skill"),
                    "answer": answer
                })

                # Evaluate the candidate's answer
                with st.spinner("Evaluating your answer..."):
                    feedback = evaluate_answers(
                        q.get("question"),
                        answer
                    )

                # Display evaluation feedback
                if isinstance(feedback, dict):
                    feedback_text = "\n".join(
                        f"**{key}:** {value}"
                        for key, value in feedback.items()
                    )
                else:
                    feedback_text = str(feedback)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": f"**Answer Feedback**\n\n{feedback_text}"
                })

                # Move to the next question
                st.session_state.current_q += 1
                nxt = st.session_state.current_q

                if nxt < total:
                    next_text = (
                        f"**Q{nxt + 1}.** "
                        f"{questions[nxt].get('question', '')}"
                    )
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": next_text
                    })
                else:
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": "That's the end of the interview. Thank you!"
                    })

                st.rerun()

        else:
            st.success("Interview complete")

            if st.session_state.answers:
                st.subheader("Your answers")
                for i, item in enumerate(
                    st.session_state.answers, start=1
                ):
                    with st.expander(f"Question {i}"):
                        st.write("**Question:**", item["question"])
                        st.write("**Your answer:**", item["answer"])
if (
    st.session_state.get("interview_started")
    and st.session_state.get("answers")
    and st.session_state.current_q >= len(st.session_state.questions)
):
    if st.button("Evaluate my answers"):
        with st.spinner("Evaluating your answers..."):
            result = evaluate_answers(
                st.session_state.answers,
                st.session_state.analysis.get("role", "this role")
            )
            st.session_state.evaluations = result.get("evaluations", [])

if "evaluations" in st.session_state:
    st.divider()
    st.header("Interview feedback")
    for i, item in enumerate(st.session_state.evaluations, start=1):
        st.subheader(f"Question {i}")
        st.write(f"Relevance: {item.get('relevance', 0)}/10")
        st.write(f"Depth: {item.get('depth', 0)}/10")
        st.write(f"Clarity: {item.get('clarity', 0)}/10")
        st.write(f"Examples: {item.get('examples', 0)}/10")
        st.write(item.get("feedback", ""))
        st.info(item.get("better_answer_tip", ""))
