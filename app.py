
import streamlit as st
import os

from openai import OpenAI

# Page configuration
st.set_page_config(
    page_title="EduReview AI",
    page_icon="📚",
    layout="centered"
)

st.title("📚 EduReview AI")
st.subheader("AI-Powered University Assignment Reviewer")

st.write(
    "A simple platform where professors publish assignments "
    "and students receive feedback on their submissions."
)

# Temporary assignment storage
if "assignment" not in st.session_state:
    st.session_state.assignment = None

if "review" not in st.session_state:
    st.session_state.review = None

# Select user role
role = st.sidebar.selectbox(
    "Select Your Role",
    ["Professor", "Student"]
)

# --------------------------------
# PROFESSOR DASHBOARD
# --------------------------------

if role == "Professor":

    st.header("👨‍🏫 Professor Dashboard")

    title = st.text_input("Assignment Title")

    instructions = st.text_area(
        "Assignment Instructions",
        height=120
    )

    requirements = st.text_area(
        "Assignment Requirements",
        placeholder="Explain the topic\nGive examples\nInclude a conclusion"
    )

    if st.button("Publish Assignment"):

        if title.strip() and instructions.strip() and requirements.strip():

            st.session_state.assignment = {
                "title": title,
                "instructions": instructions,
                "requirements": requirements
            }

            st.session_state.review = None

            st.success("Assignment published successfully!")

        else:
            st.warning("Please complete all fields.")

# --------------------------------
# STUDENT DASHBOARD
# --------------------------------

elif role == "Student":

    st.header("🎓 Student Dashboard")

    assignment = st.session_state.assignment

    if assignment is None:

        st.info("No assignment has been published yet.")

    else:

        st.subheader(assignment["title"])

        st.write("### Instructions")
        st.write(assignment["instructions"])

        st.write("### Requirements")
        st.write(assignment["requirements"])

        answer = st.text_area(
            "Enter your assignment answer",
            height=250
        )

        review_mode = st.radio(
            "Review Mode",
            ["Demo Review (Free)", "AI Review (API Key Required)"]
        )

        if st.button("Review My Assignment"):

            if len(answer.strip()) < 20:

                st.warning("Please enter a longer answer.")

            else:

                # FREE DEMO REVIEW
                if review_mode == "Demo Review (Free)":

                    words = answer.split()

                    st.session_state.review = f"""
                    ### 1. What you completed
                    You submitted an answer containing approximately
                    {len(words)} words.

                    ### 2. What is missing
                    Compare your answer with these assignment requirements:

                    {assignment["requirements"]}

                    ### 3. What needs improvement
                    - Explain your ideas more clearly.
                    - Include relevant examples.
                    - Check that every requirement is addressed.
                    - Review grammar and structure.

                    ### 4. Overall summary
                    Your submission has been received.
                    This is a basic demonstration review, not an
                    AI-generated assessment of your actual content.
                    """

                # OPENAI REVIEW
                else:

                    api_key = st.secrets.get(
                        "OPENAI_API_KEY",
                        os.getenv("OPENAI_API_KEY")
                    )

                    if not api_key:

                        st.error(
                            "No API key found. Configure OPENAI_API_KEY "
                            "in Streamlit Secrets, or use Demo Review."
                        )

                    else:

                        try:

                            client = OpenAI(api_key=api_key)

                            with st.spinner("AI is reviewing your assignment..."):

                                response = client.responses.create(
                                    model="gpt-4.1-mini",
                                    input=f"""
                                    You are EduReview AI, a helpful
                                    university assignment reviewer.

                                    ASSIGNMENT INSTRUCTIONS:
                                    {assignment["instructions"]}

                                    REQUIREMENTS:
                                    {assignment["requirements"]}

                                    STUDENT SUBMISSION:
                                    {answer}

                                    Review the submission against the
                                    instructions and requirements.

                                    Provide:
                                    1. What the student completed.
                                    2. What is missing.
                                    3. What needs improvement.
                                    4. An overall summary.

                                    Be constructive and specific.
                                    Do not invent evidence or assign
                                    an official university grade.
                                    """
                                )

                            st.session_state.review = response.output_text

                        except Exception as e:

                            st.error(
                                "AI review failed. Check your API key "
                                "and API account access."
                            )

        # DISPLAY REVIEW
        if st.session_state.review:

            st.divider()
            st.header("📋 Assignment Review")

            st.markdown(st.session_state.review)

# --------------------------------
# FOOTER
# --------------------------------

st.divider()

st.caption("EduReview AI | University Project Demonstration")
