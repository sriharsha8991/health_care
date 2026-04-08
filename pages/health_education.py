#streamlit app
import streamlit as st
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from src.agent import HealthEducationAgent
from src.validators import InputValidator
from src.logger import HealthcareLogger, log_user_action

logger = HealthcareLogger.get_logger("health_education")

# ── Topic data ──
TOPIC_CATEGORIES = {
    "Chronic Conditions": {
        "icon": "🩺",
        "topics": {
            "Diabetes": {
                "emoji": "🩸",
                "query": "Managing Type 2 Diabetes: diet, exercise, medication, and blood sugar monitoring",
                "desc": "Diet, exercise, medication & monitoring",
            },
            "Hypertension": {
                "emoji": "💉",
                "query": "Understanding and controlling high blood pressure: lifestyle changes, medications, and risks",
                "desc": "Lifestyle changes, meds & risk factors",
            },
            "Asthma": {
                "emoji": "🌬️",
                "query": "Managing asthma: triggers, inhalers, action plans, and prevention",
                "desc": "Triggers, inhalers & action plans",
            },
            "Arthritis": {
                "emoji": "🦴",
                "query": "Living with arthritis: joint care, exercise, pain management, and treatment options",
                "desc": "Joint care, exercise & pain management",
            },
        },
    },
    "Heart & Cardiovascular": {
        "icon": "❤️",
        "topics": {
            "Heart Health": {
                "emoji": "💓",
                "query": "Preventing heart disease and maintaining cardiovascular health",
                "desc": "Prevention, diet & cardiovascular care",
            },
            "Cholesterol": {
                "emoji": "🧈",
                "query": "Understanding cholesterol levels: LDL, HDL, triglycerides, and management strategies",
                "desc": "LDL, HDL, triglycerides & diet",
            },
        },
    },
    "Mental Wellness": {
        "icon": "🧠",
        "topics": {
            "Anxiety & Stress": {
                "emoji": "😰",
                "query": "Managing anxiety and stress: coping strategies, relaxation techniques, and when to seek help",
                "desc": "Coping strategies & relaxation",
            },
            "Depression": {
                "emoji": "🌧️",
                "query": "Understanding depression: symptoms, treatment options, therapy, and self-care",
                "desc": "Symptoms, therapy & self-care",
            },
            "Sleep Health": {
                "emoji": "😴",
                "query": "Improving sleep quality: sleep hygiene, insomnia management, and healthy habits",
                "desc": "Sleep hygiene & insomnia tips",
            },
        },
    },
    "Nutrition & Fitness": {
        "icon": "🥗",
        "topics": {
            "Healthy Eating": {
                "emoji": "🍎",
                "query": "Balanced nutrition: meal planning, essential nutrients, and healthy eating habits",
                "desc": "Meal planning & essential nutrients",
            },
            "Weight Management": {
                "emoji": "⚖️",
                "query": "Healthy weight management: sustainable strategies, calorie balance, and exercise",
                "desc": "Sustainable strategies & calorie balance",
            },
            "Exercise Basics": {
                "emoji": "🏃",
                "query": "Starting an exercise routine: cardio, strength training, flexibility, and safety tips",
                "desc": "Cardio, strength & flexibility basics",
            },
        },
    },
}


def main():
    st.set_page_config(
        page_title="Health Education | Healthcare Assistant",
        page_icon="📚",
        layout="wide",
    )

    # ── Custom CSS ──
    st.markdown("""
    <style>
    .topic-card {
        background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
        border-radius: 10px;
        padding: 14px 16px;
        margin-bottom: 8px;
        border-left: 4px solid #4CAF50;
        transition: transform 0.15s;
    }
    .topic-card:hover { transform: translateX(4px); }
    .topic-card h4 { margin: 0 0 4px; }
    .topic-card p  { margin: 0; color: #555; font-size: 0.92em; }

    .results-container {
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #dee2e6;
        background: #ffffff;
    }
    </style>
    """, unsafe_allow_html=True)

    st.title("📚 Health Education Center")
    st.caption("Evidence-based information on medical conditions, treatments & wellness — powered by AI research")

    # ── Sidebar ──
    with st.sidebar:
        st.markdown("### 💡 Tips for Better Results")
        st.markdown("""
        **Be Specific:**
        - ✅ "Managing diabetes with diet"
        - ⚠️ "Tell me about diabetes"

        **Include Context:**
        - Mention your age group
        - Note relevant conditions
        - Describe your lifestyle
        """)

        st.markdown("---")
        st.markdown("### 📋 You Can Ask About")
        ask_about = [
            "Symptoms & causes",
            "Treatment options",
            "Prevention strategies",
            "Lifestyle modifications",
            "When to see a doctor",
            "Medication side effects",
            "Diet & nutrition",
            "Exercise recommendations",
        ]
        for item in ask_about:
            st.markdown(f"- {item}")

        st.markdown("---")
        st.warning("""
        **⚠️ Disclaimer**

        Educational information only — not medical advice.

        Always consult qualified healthcare providers for diagnosis, treatment, and medical decisions.
        """)

    # ── Main content ──
    tab_browse, tab_search = st.tabs(["🔖 Browse Topics", "🔍 Ask a Question"])

    # ─────────────────────────────────
    # TAB 1 — Browse Topics
    # ─────────────────────────────────
    with tab_browse:
        st.markdown("#### Select a topic to generate an in-depth education report")

        for cat_name, cat_data in TOPIC_CATEGORIES.items():
            with st.expander(f"{cat_data['icon']}  **{cat_name}**", expanded=True):
                cols = st.columns(len(cat_data["topics"]))
                for col, (topic_name, topic_info) in zip(cols, cat_data["topics"].items()):
                    with col:
                        st.markdown(
                            f"""<div class="topic-card">
                            <h4>{topic_info['emoji']} {topic_name}</h4>
                            <p>{topic_info['desc']}</p>
                            </div>""",
                            unsafe_allow_html=True,
                        )
                        if st.button(
                            f"Learn about {topic_name}",
                            key=f"topic_{cat_name}_{topic_name}",
                            use_container_width=True,
                        ):
                            st.session_state["topic"] = topic_info["query"]
                            st.session_state["_run_query"] = True

        # Auto-run if a topic button was just pressed
        if st.session_state.get("_run_query"):
            st.session_state["_run_query"] = False
            _generate_report(st.session_state["topic"])

    # ─────────────────────────────────
    # TAB 2 — Custom Search
    # ─────────────────────────────────
    with tab_search:
        with st.form("health_education_form", clear_on_submit=False):
            patient_concern = st.text_area(
                "What would you like to learn about?",
                value=st.session_state.get("topic", ""),
                placeholder="Example: How to manage high cholesterol through diet and exercise",
                height=100,
            )

            st.markdown("##### 📋 Personalize (optional)")
            col1, col2 = st.columns(2)

            with col1:
                age = st.number_input(
                    "Age",
                    min_value=0,
                    max_value=120,
                    value=None,
                    help="Helps provide age-appropriate information",
                )
                medical_history = st.text_input(
                    "Relevant Medical History",
                    placeholder="e.g., Diagnosed with hypertension in 2020",
                )

            with col2:
                lifestyle = st.text_input(
                    "Lifestyle Information",
                    placeholder="e.g., Sedentary job, exercises 3×/week",
                )

            submitted = st.form_submit_button(
                "🔎 Get Health Information", type="primary", use_container_width=True
            )

        if submitted:
            if not patient_concern or len(patient_concern.strip()) < 10:
                st.error("⚠️ Please provide a detailed health question (at least 10 characters).")
                return

            sanitized_concern = InputValidator.sanitize_text_input(patient_concern, 500)
            sanitized_history = InputValidator.sanitize_text_input(medical_history, 200) if medical_history else None
            sanitized_lifestyle = InputValidator.sanitize_text_input(lifestyle, 200) if lifestyle else None

            if age is not None:
                is_valid, error = InputValidator.validate_age(age)
                if not is_valid:
                    st.error(f"⚠️ {error}")
                    return

            _generate_report(
                sanitized_concern,
                age=age,
                medical_history=sanitized_history,
                lifestyle=sanitized_lifestyle,
            )


def _generate_report(concern, age=None, medical_history=None, lifestyle=None):
    """Generate and display a health education report."""
    try:
        with st.spinner("🔄 Researching and compiling information — this may take a moment…"):
            health_agent = HealthEducationAgent()
            analysis = health_agent.provide_health_education(
                patient_concern=concern,
                age=age,
                medical_history=medical_history,
                lifestyle=lifestyle,
            )

            log_user_action("health_education_requested", None, {
                "concern": concern[:50],
                "has_age": age is not None,
                "has_history": medical_history is not None,
            })

        st.markdown("---")
        st.success("✅ **Health Education Report Generated**")

        with st.container(border=True):
            st.markdown(analysis)

        # Actions row
        col_dl, col_clr = st.columns([3, 1])
        with col_dl:
            st.download_button(
                label="📥 Download Report",
                data=analysis,
                file_name=f"health_education_{concern[:30].replace(' ', '_')}.md",
                mime="text/markdown",
                use_container_width=True,
            )
        with col_clr:
            if st.button("✕ Clear", key="clear_report", use_container_width=True):
                if "topic" in st.session_state:
                    del st.session_state["topic"]
                st.rerun()

        # Additional resources
        st.info("""
        📚 **Trusted Resources for Further Reading:**
        - [CDC Health Information](https://www.cdc.gov/)
        - [Mayo Clinic](https://www.mayoclinic.org/)
        - [NIH MedlinePlus](https://medlineplus.gov/)
        - [WHO Health Topics](https://www.who.int/health-topics)

        💡 **Remember:** This information is for educational purposes. Always consult healthcare professionals for medical advice.
        """)

    except Exception as e:
        logger.error(f"Error generating health education report: {str(e)}")
        st.error("❌ An error occurred while generating the report.")
        st.info("💡 Please try again with different parameters or contact support if the issue persists.")


if __name__ == "__main__":
    main()