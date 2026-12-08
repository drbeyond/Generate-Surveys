import streamlit as st
from groq import Groq
import os

DEFAULT_MODEL = "openai/gpt-oss-120b"

# Page configuration
st.set_page_config(
    page_title="Non-Profit Mental Health & Academic Stress Survey Generator",
    page_icon="📋",
    layout="centered"
)

st.title("📋 Survey Generator: Academic Stress & Mental Health")
st.markdown(
    "Generate ethical, empathetic, and structured survey questionnaires for "
    "your not-for-profit research and community support initiatives."
)

# Sidebar for API Key & Model Settings
with st.sidebar:
    st.header("⚙️ Configuration")
    api_key = st.text_input(
        "Enter your Groq API Key",
        type="password",
        value=os.environ.get("GROQ_API_KEY", ""),
        help="Get a free API key from console.groq.com"
    )

    model_choice = st.text_input(
        "Groq Model ID",
        value=DEFAULT_MODEL,
        help="Default model set to openai/gpt-oss-120b"
    )

    st.markdown("---")
    st.caption(
        "Built for not-for-profit research. Always review questions with an "
        "ethics board or mental health professional before distribution."
    )

# Main Input Form
with st.form("survey_form"):
    target_audience = st.selectbox(
        "Target Audience",
        [
            "High School Students",
            "Undergraduate University Students",
            "Graduate / PhD Researchers",
            "Educators & Academic Staff",
            "General Student Population"
        ]
    )

    focus_areas = st.multiselect(
        "Focus Areas to Include",
        [
            "Workload & Time Management",
            "Emotional Exhaustion & Burnout",
            "Sleep & Physical Well-being",
            "Anxiety & Academic Pressure",
            "Support Systems & Campus Resources",
            "Financial Stress Affecting Studies"
        ],
        default=[
            "Workload & Time Management",
            "Emotional Exhaustion & Burnout",
            "Support Systems & Campus Resources"
        ]
    )

    col1, col2 = st.columns(2)
    with col1:
        num_questions = st.slider("Number of Questions", min_value=5, max_value=25, value=10)
    with col2:
        question_format = st.selectbox(
            "Question Style",
            [
                "Mixed (Likert Scale + Multiple Choice + Open-Ended)",
                "Strictly Likert Scale (1-5 Rating)",
                "Qualitative / Open-Ended Focused"
            ]
        )

    additional_context = st.text_area(
        "Additional Context or Specific Goals (Optional)",
        placeholder="e.g., Collecting baseline data to launch a free peer-counseling program, keeping the survey under 5 minutes..."
    )

    submitted = st.form_submit_button("Generate Survey", type="primary")

# Generation Logic
if submitted:
    if not api_key:
        st.error("⚠️ Please enter your Groq API Key in the sidebar to proceed.")
    elif not focus_areas:
        st.warning("⚠️ Please select at least one focus area.")
    elif not model_choice.strip():
        st.warning("⚠️ Please specify a Groq model ID.")
    else:
        with st.spinner(f"Drafting ethical survey questions with {model_choice.strip()}..."):
            try:
                client = Groq(api_key=api_key.strip())

                system_prompt = (
                    "You are an expert survey methodologist and ethical researcher specializing in "
                    "non-profit public health, educational psychology, and student well-being. "
                    "Your goal is to design clear, unbiased, non-judgmental, and empathetic survey instruments. "
                    "Rules:\n"
                    "1. Never ask diagnostic medical questions (avoid diagnosing clinical depression or anxiety disorders).\n"
                    "2. Use person-first, supportive, and accessible language.\n"
                    "3. Include a brief, clear Participant Consent & Anonymity Disclaimer at the top.\n"
                    "4. Include a supportive Closing Note with a reminder to reach out to local/campus support helplines if the participant feels overwhelmed.\n"
                    "5. Format the output cleanly in Markdown with clear response options for each question."
                )

                user_prompt = f"""
                Please generate a complete survey for a not-for-profit organization with the following parameters:
                - **Target Audience:** {target_audience}
                - **Focus Areas:** {', '.join(focus_areas)}
                - **Total Questions:** {num_questions}
                - **Question Format:** {question_format}
                - **Additional Context:** {additional_context if additional_context else 'General non-profit assessment'}

                Organize the survey logically by section, starting with the consent notice and ending with a supportive closing statement.
                """

                chat_completion = client.chat.completions.create(
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    model=model_choice.strip(),
                    temperature=0.5,
                    max_tokens=2500,
                )

                survey_output = chat_completion.choices[0].message.content

                st.success("✅ Survey Generated Successfully!")
                st.markdown("---")
                st.markdown(survey_output)

                # Download Button
                st.download_button(
                    label="📥 Download Survey as Markdown (.md)",
                    data=survey_output,
                    file_name="academic_stress_mental_health_survey.md",
                    mime="text/markdown"
                )

            except Exception as e:
                st.error(f"An error occurred while communicating with Groq API: {e}")
