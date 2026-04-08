# in src/ui_components.py

import streamlit as st

def render_input_form():
    """Renders a form in Streamlit for collecting user input."""

    with st.form("health_concern_form"):
        role = st.text_input("What is your health concern? (e.g., Managing high blood pressure)", placeholder="Managing high blood pressure")
        experience = st.number_input("Age:", min_value=0, max_value=120, value=30, step=1)
        skills = st.text_area("Relevant Medical History:", placeholder="Hypertension, history of heart disease")
        industry = st.text_input("Lifestyle (diet, exercise, etc.):", placeholder="Sedentary, eats fast food regularly")
        company_size = st.text_input("Any other relevant info?:", placeholder="Family history of diabetes")
        location = st.text_input("Preferred language for output:", placeholder="English", value="English")

        submitted = st.form_submit_button("Analyze")

        if submitted:
            return {
                "role": role,
                "experience": experience,
                "skills": skills,
                "industry": industry,
                "company_size": company_size,
                "location": location,
            }
    return None # Return None if the form is not submitted