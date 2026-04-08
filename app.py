import streamlit as st

def main():
    # Configure page settings
    st.set_page_config(
        page_title="Healthcare Virtual Assistant",
        page_icon="🏥",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # Custom CSS for better UI
    st.markdown("""
    <style>
    .big-font {
        font-size:20px !important;
        font-weight: bold;
    }
    .feature-card {
        padding: 20px;
        border-radius: 10px;
        background-color: #f0f2f6;
        margin: 10px 0;
    }
    .stButton>button {
        width: 100%;
        border-radius: 10px;
        height: 3em;
        font-weight: bold;
    }
    </style>
    """, unsafe_allow_html=True)

    # Header section with welcome message
    st.title("🏥 Healthcare Virtual Assistant")
    st.markdown("### Your 24/7 AI-Powered Health Companion")
    
    # Quick stats/features highlight
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("AI Features", "7+", "Services")
    with col2:
        st.metric("Availability", "24/7", "Always On")
    with col3:
        st.metric("Response", "< 5s", "Avg Time")
    with col4:
        st.metric("Languages", "Voice+Text", "Input")
    
    st.markdown("---")

    # Main features section
    st.markdown("## 🌟 Core Services")
    st.markdown("*Select a service below to get started*")
    st.markdown("")
    
    # Create two rows of feature cards
    row1_col1, row1_col2 = st.columns(2)
    row2_col1, row2_col2 = st.columns(2)

    with row1_col1:
        with st.container():
            st.markdown("### 🔍 Symptom Checker")
            st.markdown("**Chat with AI to understand your symptoms**")
            st.markdown("""
            ✓ Natural conversation interface  
            ✓ Detailed symptom analysis  
            ✓ Professional recommendations  
            ✓ Instant response
            """)
            if st.button("🚀 Start Symptom Check", key="symptom", type="primary", use_container_width=True):
                st.switch_page("pages/symptom_check.py")

    with row1_col2:
        with st.container():
            st.markdown("### 📅 Appointment Booking")
            st.markdown("**Schedule with healthcare providers**")
            st.markdown("""
            ✓ Real-time availability  
            ✓ Multiple appointment types  
            ✓ Email confirmations  
            ✓ Google Calendar sync
            """)
            if st.button("📆 Book Appointment", key="appointment", type="primary", use_container_width=True):
                st.switch_page("pages/appointment_booking.py")

    with row2_col1:
        with st.container():
            st.markdown("### 🔬 Lab Results Interpreter")
            st.markdown("**Understand your lab reports instantly**")
            st.markdown("""
            ✓ Upload images or PDFs  
            ✓ Clear medical explanations  
            ✓ Highlight abnormal values  
            ✓ Visual analysis
            """)
            if st.button("📊 Analyze Lab Results", key="lab", type="primary", use_container_width=True):
                st.switch_page("pages/lab_results.py")

    with row2_col2:
        with st.container():
            st.markdown("### 🚨 Emergency Guidance")
            st.markdown("**Immediate first-aid instructions**")
            st.markdown("""
            ✓ Voice & text input  
            ✓ Step-by-step guidance  
            ✓ Emergency contacts  
            ✓ Quick action guides
            """)
            if st.button("🆘 Emergency Help", key="emergency", type="primary", use_container_width=True):
                st.switch_page("pages/emergency.py")

    # Additional features section
    st.markdown("---")
    st.markdown("## 🌿 Wellness & Education")
    col1, col2, col3 = st.columns(3)

    with col1:
        with st.container():
            st.markdown("#### 💪 Lifestyle Coaching")
            st.write("Personalized nutrition, exercise & wellness advice")
            if st.button("Start Wellness Journey", key="lifestyle", use_container_width=True):
                st.switch_page("pages/lifestyle.py")

    with col2:
        with st.container():
            st.markdown("#### 📚 Health Education")
            st.write("Learn about conditions, treatments & prevention")
            if st.button("Browse Health Topics", key="education", use_container_width=True):
                st.switch_page("pages/health_education.py")

    with col3:
        with st.container():
            st.markdown("#### 📧 Email Services")
            st.write("Healthcare communications & reminders")
            if st.button("Manage Emails", key="email", use_container_width=True):
                st.switch_page("pages/send_email.py")

    # Getting started section
    st.markdown("---")
    st.markdown("## 🚀 How It Works")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("### 1️⃣")
        st.markdown("**Choose Service**")
        st.write("Select from our 7+ AI-powered features")
        
    with col2:
        st.markdown("### 2️⃣")
        st.markdown("**Provide Info**")
        st.write("Describe your symptoms, upload files, or ask questions")
        
    with col3:
        st.markdown("### 3️⃣")
        st.markdown("**Get Guidance**")
        st.write("Receive instant AI analysis and recommendations")
        
    with col4:
        st.markdown("### 4️⃣")
        st.markdown("**Take Action**")
        st.write("Book appointments, save results, follow advice")

    # FAQ Section
    st.markdown("---")
    st.markdown("## ❓ Frequently Asked Questions")
    
    with st.expander("✅ Is this service free?"):
        st.write("Yes! All AI-powered health guidance is completely free. Appointment booking and other premium features may have associated costs.")
    
    with st.expander("✅ Is my health data secure?"):
        st.write("Absolutely. Your data is stored locally and never shared with third parties except Google APIs for AI processing. All communications are logged for your safety.")
    
    with st.expander("✅ Can I use this instead of seeing a doctor?"):
        st.write("No. This AI assistant provides information and guidance only. Always consult qualified healthcare professionals for medical decisions, diagnoses, and treatments.")
    
    with st.expander("✅ What languages are supported?"):
        st.write("Currently English text and voice input. Multi-language support coming soon.")

    # Disclaimer
    st.markdown("---")
    st.error("""
    ⚠️ **IMPORTANT MEDICAL DISCLAIMER**
    
    This virtual assistant uses AI to provide general health information and guidance. It is **NOT** a substitute for:
    - Professional medical advice
    - Medical diagnosis
    - Treatment recommendations
    - Emergency medical services
    
    **Always consult qualified healthcare providers** for medical decisions. In emergencies, call 911 (US) or 108 (India).
    """)
    
    # Footer
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.caption("💡 Powered by Google Gemini AI")
    with col2:
        st.caption("🔒 Your data is secure")
    with col3:
        st.caption("📱 Available 24/7")

if __name__ == "__main__":
    main()
