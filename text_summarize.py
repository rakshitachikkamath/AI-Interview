import streamlit as st
from LLM import ask_ai

st.title("AI-Powered Text Summarizer")

st.write("Enter a paragraph or article to generate a short summary.")

# Text input
text = st.text_area(
    "Enter your text",
    height=250,
    placeholder="Paste your paragraph or article here..."
)

# Summarize button
if st.button("Summarize"):

    if not text.strip():
        st.warning("Please enter some text to summarize.")

    else:
        with st.spinner("Generating summary..."):

            prompt = f"""
            Summarize the following text in simple English.
            Keep it short and include the main points.

            Text:
            {text}
            """

            try:
                summary = ask_ai(prompt)

                st.subheader("Generated Summary")
                st.write(summary)

            except Exception as e:
                st.error(f"Error generating summary: {e}")