import streamlit as st
import os
from dotenv import load_dotenv
from google import genai
from pypdf import PdfReader
from io import BytesIO


# Load API key
load_dotenv()

API_KEY = st.secrets.get(
    "GEMINI_API_KEY",
    os.getenv("GEMINI_API_KEY", "")
)

if API_KEY:
    client = genai.Client(api_key=API_KEY)
else:
    client = None
# Page configuration
st.set_page_config(
    page_title="AI Study Buddy",
    page_icon="📚",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>

/* Main background */
.stApp {
    background: linear-gradient(135deg, #eef2ff, #f5eaff, #e0f2fe);
}

/* Main title */
.main-title {
    font-size: 48px;
    font-weight: 800;
    color: #4338ca;
    text-align: center;
    margin-bottom: 5px;
}

/* Subtitle */
.subtitle {
    font-size: 19px;
    color: #475569;
    text-align: center;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #312e81, #6366f1);
}

section[data-testid="stSidebar"] * {
    color: white !important;
}

/* Headings */
h1, h2, h3 {
    color: #312e81;
}

/* Buttons */
div.stButton > button {
    background: linear-gradient(90deg, #6366f1, #8b5cf6);
    color: white;
    border: none;
    border-radius: 12px;
    padding: 10px 22px;
    font-weight: bold;
}

div.stButton > button:hover {
    background: #4338ca;
    color: white;
    border: none;
}

/* Information cards */
div[data-testid="stAlert"] {
    border-radius: 14px;
}

/* Text input */
.stTextInput input {
    border-radius: 10px;
}

/* File uploader */
section[data-testid="stFileUploader"] {
    background-color: rgba(255,255,255,0.6);
    border-radius: 12px;
    padding: 15px;
}

</style>
""", unsafe_allow_html=True)

st.sidebar.title("📚 AI Study Buddy")
st.sidebar.write("Your Personal AI Teacher")

menu = st.sidebar.radio(
    "Choose Your Option",
    ["Home", "My Notes", "AI Chat", "Quiz Generator"]
)

# Home Page
if menu == "Home":

    st.header("👋 Welcome to Your AI Learning Space!")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.info("📝 Notes Summarizer")

    with col2:
        st.success("❓ MCQ Generator")

    with col3:
        st.warning("🎯 AI Quiz")

    st.subheader("✨ What Can You Do?")

    st.write("""
    - Upload your study materials.
    - Ask questions using Gemini AI.
    - Summarize lengthy notes.
    - Generate quizzes for practice.
    """)


# PDF Upload
elif menu == "My Notes":

    st.header("📂 Upload Your Study Notes")

    uploaded_file = st.file_uploader(
        "Choose your PDF file",
        type=["pdf"]
    )

    if uploaded_file:

        try:
            pdf = PdfReader(BytesIO(uploaded_file.getvalue()))

            pdf_text = ""

            for page in pdf.pages:
                pdf_text += page.extract_text() or ""

            st.session_state["notes"] = pdf_text

            st.success("PDF uploaded successfully!")

            st.write("Total pages:", len(pdf.pages))

            if pdf_text.strip():
                with st.expander("View Extracted Text"):
                    st.write(pdf_text[:5000])
            else:
                st.warning("No readable text found in this PDF.")

        except Exception as e:
            st.error(f"PDF Error: {e}")

    if st.button("Summarize My Notes"):

        notes = st.session_state.get("notes", "")

        if not client:
            st.error("Please configure your Gemini API key.")

        elif notes.strip():

            with st.spinner("AI is summarizing your notes..."):

                try:
                    response = client.models.generate_content(
                        model="gemini-3.5-flash",
                        contents=f"Summarize these study notes in simple language:\n{notes[:20000]}"
                    )

                    st.subheader("📝 Summary")
                    st.write(response.text)

                except Exception as e:
                    st.error(f"Something went wrong: {e}")

        else:
            st.warning("Please upload a PDF first.")


# AI Chat
elif menu == "AI Chat":

    st.header("🤖 Ask Your AI Study Buddy")

    question = st.text_input(
        "Enter your question here"
    )

    if st.button("Ask AI 🚀"):

        if not client:
            st.error("Please configure your Gemini API key.")

        elif question.strip():

            with st.spinner("AI is thinking..."):

                try:
                    response = client.models.generate_content(
                        model="gemini-3.5-flash",
                        contents=question
                    )

                    st.success("AI Response")
                    st.write(response.text)

                except Exception as e:
                    st.error(f"Something went wrong: {e}")

        else:
            st.warning("Please enter a question.")


# Quiz Generator
elif menu == "Quiz Generator":

    st.header("🎯 AI Quiz Generator")

    topic = st.text_input(
        "Enter a topic for your quiz"
    )

    if st.button("Generate Quiz"):

        if not client:
            st.error("Please configure your Gemini API key.")

        elif topic.strip():

            with st.spinner("Generating your quiz..."):

                try:
                    response = client.models.generate_content(
                        model="gemini-3.5-flash",
                        contents=f"""
                        Generate 5 multiple choice questions
                        about {topic}.
                        Give 4 options and the correct answer
                        for each question.
                        """
                    )

                    st.subheader("Your AI Generated Quiz")
                    st.write(response.text)

                except Exception as e:
                    st.error(f"Something went wrong: {e}")

        else:
            st.warning("Please enter a topic.")
