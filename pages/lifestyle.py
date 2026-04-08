import streamlit as st

# Page config must be the first Streamlit command
st.set_page_config(
    page_title="Lifestyle Coach | Healthcare Assistant",
    page_icon="💪",
    layout="wide"
)

import google.generativeai as genai
import os
from datetime import datetime, timedelta
import sys
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from pages.send_email import EmailHandler
from src.config import Config
from src.validators import InputValidator, validate_lifestyle_form
from src.logger import HealthcareLogger, log_user_action
from src.data_store import get_data_store

logger = HealthcareLogger.get_logger("lifestyle_coach")
data_store = get_data_store()

# Configure Gemini with centralized config
config = Config.get_gemini_config()
genai.configure(api_key=config["api_key"])
model = genai.GenerativeModel(config["model"])

class LifestyleCoach:
    def __init__(self):
        self.categories = {
            "nutrition": {"icon": "🥗", "name": "Nutrition", "color": "#4CAF50"},
            "exercise": {"icon": "💪", "name": "Exercise & Fitness", "color": "#FF9800"},
            "stress": {"icon": "🧘‍♀️", "name": "Stress Management", "color": "#9C27B0"},
            "sleep": {"icon": "😴", "name": "Sleep Quality", "color": "#2196F3"}
        }
        self.email_handler = EmailHandler()
    
    def generate_advice(self, category, user_info):
        """Generate personalized lifestyle advice using Gemini with enhanced prompting."""
        prompts = {
            "nutrition": f"""As a certified nutritionist, provide comprehensive dietary guidance:

**Client Profile:**
- Goals: {user_info.get('goals', 'Not specified')}
- Dietary Restrictions: {user_info.get('restrictions', 'None')}
- Current Diet: {user_info.get('current_diet', 'Not specified')}

**Provide:**
1. 🎯 **Goal Analysis** - Assess their goals and timeline
2. 🍽️ **Meal Plan Suggestions** - Specific breakfast, lunch, dinner ideas
3. 🥬 **Key Nutrients** - What to focus on and why
4. ⚠️ **Foods to Limit** - What to reduce or avoid
5. 💡 **Practical Tips** - Easy changes to implement today
6. 📊 **Weekly Action Plan** - Step-by-step weekly progression

Keep advice practical, achievable, and motivating.""",
            
            "exercise": f"""As a certified fitness coach, create a personalized workout strategy:

**Client Profile:**
- Fitness Level: {user_info.get('fitness_level', 'Not specified')}
- Goals: {user_info.get('goals', 'Not specified')}
- Limitations: {user_info.get('limitations', 'None')}

**Provide:**
1. 🎯 **Goal Assessment** - Realistic timeline and expectations
2. 🏋️ **Weekly Schedule** - Day-by-day workout plan
3. 💪 **Specific Exercises** - Name exercises with sets/reps
4. 🔥 **Cardio Recommendations** - Type, duration, frequency
5. 🧘 **Recovery Protocol** - Rest days and stretching
6. 📈 **Progress Tracking** - Metrics to monitor
7. ⚠️ **Safety Tips** - Avoiding injury with limitations

Format with clear daily structure.""",
            
            "stress": f"""As a wellness and mindfulness coach, provide stress management strategies:

**Client Profile:**
- Stress Triggers: {user_info.get('stress_triggers', 'Not specified')}
- Current Methods: {user_info.get('current_methods', 'None')}
- Lifestyle: {user_info.get('lifestyle', 'Not specified')}

**Provide:**
1. 🧠 **Trigger Analysis** - Understanding your stress patterns
2. 🧘‍♀️ **Mindfulness Techniques** - Meditation, breathing exercises (with how-to)
3. 📝 **Daily Practices** - Morning and evening routines
4. 🎯 **Coping Strategies** - For acute stress moments
5. 🏃 **Physical Activities** - Movement for stress relief
6. 🛌 **Lifestyle Changes** - Long-term adjustments
7. 📱 **Digital Detox** - Managing technology stress

Include specific 5-minute exercises to try immediately.""",
            
            "sleep": f"""As a sleep specialist, provide comprehensive sleep improvement guidance:

**Client Profile:**
- Sleep Pattern: {user_info.get('sleep_pattern', 'Not specified')}
- Sleep Issues: {user_info.get('sleep_issues', 'Not specified')}
- Daily Routine: {user_info.get('daily_routine', 'Not specified')}

**Provide:**
1. 😴 **Sleep Assessment** - Analyzing current patterns
2. 🌙 **Sleep Hygiene Rules** - Essential bedroom and routine changes
3. ⏰ **Optimal Schedule** - Recommended sleep/wake times
4. 🚫 **Evening Don'ts** - What to avoid before bed (caffeine, screens, etc.)
5. ✅ **Evening Do's** - Pre-sleep rituals that work
6. 💊 **Natural Remedies** - Supplements, teas, relaxation techniques
7. 📊 **30-Day Plan** - Progressive sleep improvement strategy

Include specific hour-by-hour evening routine."""
        }
        
        try:
            prompt = prompts[category]
            response = model.generate_content(prompt)
            logger.info(f"Generated {category} advice")
            return response.text
        except Exception as e:
            logger.error(f"Error generating advice: {e}")
            raise

def main():
    
    st.title("🌟 Lifestyle Coaching Assistant")
    st.markdown("### Personalized Guidance for Nutrition, Fitness, Stress & Sleep")
    
    coach = LifestyleCoach()
    
    # Category selection with visual cards
    st.markdown("## 🎯 Choose Your Focus Area")
    col1, col2, col3, col4 = st.columns(4)
    
    category_selected = st.session_state.get('selected_category', None)
    
    for idx, (cat_key, cat_info) in enumerate(coach.categories.items()):
        col = [col1, col2, col3, col4][idx]
        with col:
            if st.button(
                f"{cat_info['icon']} {cat_info['name']}",
                key=f"cat_{cat_key}",
                use_container_width=True,
                type="primary" if category_selected == cat_key else "secondary"
            ):
                st.session_state['selected_category'] = cat_key
                st.rerun()
    
    if not category_selected:
        st.info("👆 **Select a category above to get started**")
        
        # Show quick overview
        st.markdown("---")
        st.markdown("### 📚 What We Offer")
        
        for cat_key, cat_info in coach.categories.items():
            with st.expander(f"{cat_info['icon']} {cat_info['name']}"):
                descriptions = {
                    "nutrition": "Get personalized meal plans, nutrient guidance, and dietary strategies tailored to your goals and restrictions.",
                    "exercise": "Receive custom workout plans based on your fitness level, goals, and physical limitations.",
                    "stress": "Learn effective stress management techniques, mindfulness practices, and daily coping strategies.",
                    "sleep": "Improve your sleep quality with personalized sleep hygiene tips and bedtime routine recommendations."
                }
                st.write(descriptions[cat_key])
        return
    
    # Show selected category
    cat_info = coach.categories[category_selected]
    st.markdown(f"## {cat_info['icon']} {cat_info['name']} Coaching")
    
    # User Information Form
    with st.form("lifestyle_form", clear_on_submit=False):
        st.markdown("### 📋 Your Information")
        
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Name *", placeholder="John Doe")
            email = st.text_input("Email *", placeholder="john@example.com")
        with col2:
            age = st.number_input("Age (optional)", min_value=10, max_value=100, value=None)
            send_email = st.checkbox("📧 Send me the advice by email", value=True)
        
        st.markdown(f"### {cat_info['icon']} Category-Specific Details")
        
        user_info = {}
        
        if category_selected == "nutrition":
            user_info = {
                "goals": st.text_area(
                    "🎯 Your Nutrition Goals *",
                    placeholder="e.g., Lose 10 pounds, Build muscle, Eat healthier...",
                    help="Be specific about what you want to achieve",
                    height=80
                ),
                "restrictions": st.text_input(
                    "🚫 Dietary Restrictions",
                    placeholder="e.g., Vegetarian, Gluten-free, Lactose intolerant...",
                    help="Any foods you avoid or can't eat"
                ),
                "current_diet": st.text_area(
                    "🍽️ Current Diet",
                    placeholder="e.g., Skip breakfast, Fast food for lunch, Light dinner...",
                    help="Describe your typical daily eating patterns",
                    height=80
                )
            }
            
        elif category_selected == "exercise":
            user_info = {
                "fitness_level": st.select_slider(
                    "💪 Current Fitness Level *",
                    options=["Beginner", "Intermediate", "Advanced"],
                    help="Be honest about your current level"
                ),
                "goals": st.text_area(
                    "🎯 Fitness Goals *",
                    placeholder="e.g., Run a 5K, Build strength, Lose weight...",
                    height=80
                ),
                "limitations": st.text_input(
                    "⚠️ Physical Limitations",
                    placeholder="e.g., Bad knees, Lower back pain, Recent surgery...",
                    help="Any injuries or conditions we should know about"
                )
            }
            
        elif category_selected == "stress":
            user_info = {
                "stress_triggers": st.text_area(
                    "😰 What Triggers Your Stress? *",
                    placeholder="e.g., Work deadlines, Family issues, Financial worries...",
                    height=80
                ),
                "current_methods": st.text_input(
                    "🛠️ Current Coping Methods",
                    placeholder="e.g., Exercise, Meditation, Talking to friends...",
                    help="What do you currently do to manage stress?"
                ),
                "lifestyle": st.text_area(
                    "📅 Daily Lifestyle",
                    placeholder="e.g., Work 9-5, Commute 1 hour, Exercise evenings...",
                    height=80
                )
            }
            
        else:  # sleep
            user_info = {
                "sleep_pattern": st.text_input(
                    "⏰ Current Sleep Schedule *",
                    placeholder="e.g., Bed at 11 PM, wake at 6 AM, sleep 5-6 hours...",
                    help="When do you typically sleep and wake?"
                ),
                "sleep_issues": st.text_area(
                    "😴 Sleep Issues *",
                    placeholder="e.g., Can't fall asleep, Wake up frequently, Wake too early...",
                    help="What specific problems are you experiencing?",
                    height=80
                ),
                "daily_routine": st.text_area(
                    "📅 Daily Routine",
                    placeholder="e.g., Office work, Screen time until late, Evening workouts...",
                    help="Describe your typical day",
                    height=80
                )
            }
        
        submitted = st.form_submit_button("✨ Get Personalized Advice", type="primary", use_container_width=True)
    
    # Process submission
    if submitted:
        # Validation
        errors = []
        
        if not name or len(name.strip()) < 2:
            errors.append("Please enter your name")
        
        if email:
            is_valid, error = InputValidator.validate_email(email)
            if not is_valid:
                errors.append(error)
        else:
            errors.append("Please enter your email")
        
        # Check required fields in user_info
        for key, value in user_info.items():
            if "*" in key or (isinstance(value, str) and not value.strip()):
                if category_selected == "nutrition" and key == "goals" and not value:
                    errors.append("Please specify your nutrition goals")
                elif category_selected == "exercise" and key in ["fitness_level", "goals"] and not value:
                    errors.append("Please fill in all required fitness fields")
                elif category_selected == "stress" and key == "stress_triggers" and not value:
                    errors.append("Please describe your stress triggers")
                elif category_selected == "sleep" and key in ["sleep_pattern", "sleep_issues"] and not value:
                    errors.append("Please describe your sleep pattern and issues")
        
        if errors:
            for error in errors:
                st.error(f"⚠️ {error}")
        else:
            try:
                with st.spinner("🔄 Creating your personalized plan... This may take 30-60 seconds."):
                    # Generate advice
                    advice = coach.generate_advice(category_selected, user_info)
                    
                    # Save to storage
                    data_store.save_lifestyle_goals(email, {
                        "name": name,
                        "category": category_selected,
                        "user_info": user_info,
                        "advice": advice[:500]  # Store summary
                    })
                    
                    # Log action
                    log_user_action("lifestyle_advice_generated", email, {
                        "category": category_selected,
                        "has_age": age is not None
                    })
                    
                    # Display success
                    st.success(f"✅ **Your Personalized {cat_info['name']} Plan is Ready!**")
                    st.markdown("---")
                    st.markdown(advice)
                    
                    # Download option
                    st.download_button(
                        label="📥 Download Your Plan",
                        data=advice,
                        file_name=f"{category_selected}_plan_{name.replace(' ', '_')}.md",
                        mime="text/markdown",
                        use_container_width=True
                    )
                    
                    # Send email if requested
                    if send_email:
                        try:
                            subject = f"Your Personalized {cat_info['name']} Plan"
                            if coach.email_handler.send_email(email, subject, advice):
                                st.success("📧 Plan sent to your email!")
                            else:
                                st.warning("⚠️ Email sending failed, but you can download the plan above")
                        except Exception as e:
                            logger.error(f"Email error: {e}")
                            st.warning("⚠️ Couldn't send email, but your plan is ready above")
                    
                    # Next steps
                    st.markdown("---")
                    st.info(f"""
                    ### 🎯 Next Steps:
                    1. **Review** your personalized plan carefully
                    2. **Start small** - implement one change at a time
                    3. **Track progress** - note improvements and challenges
                    4. **Stay consistent** - results take time
                    5. **Adjust** - revisit and refine as needed
                    
                    💡 **Tip:** Set a reminder to review your plan weekly!
                    """)
                    
            except Exception as e:
                logger.error(f"Error generating lifestyle advice: {e}")
                error_msg = str(e)
                if '429' in error_msg or 'ResourceExhausted' in error_msg or 'quota' in error_msg.lower():
                    st.error("\u26a0\ufe0f AI service is temporarily overloaded (rate limit). Please wait a minute and try again.")
                else:
                    st.error("\u274c An error occurred. Please try again.")
    
    # Sidebar with tips
    with st.sidebar:
        st.markdown(f"### {cat_info['icon']} {cat_info['name']} Tips")
        
        tips = {
            "nutrition": [
                "🥗 Eat whole, unprocessed foods",
                "💧 Drink 8 glasses of water daily",
                "🍽️ Practice portion control",
                "⏰ Don't skip meals",
                "📝 Keep a food journal"
            ],
            "exercise": [
                "🏃 Start slow and progress gradually",
                "💪 Mix cardio and strength training",
                "🧘 Include flexibility work",
                "😴 Allow recovery days",
                "📊 Track your workouts"
            ],
            "stress": [
                "🧘‍♀️ Practice daily meditation",
                "🚶 Take regular breaks",
                "😴 Prioritize sleep",
                "👥 Connect with others",
                "📵 Limit screen time"
            ],
            "sleep": [
                "⏰ Keep consistent sleep schedule",
                "🌡️ Cool, dark bedroom",
                "📵 No screens 1hr before bed",
                "☕ Avoid caffeine after 2 PM",
                "🛁 Relaxing bedtime routine"
            ]
        }
        
        for tip in tips[category_selected]:
            st.markdown(f"- {tip}")
        
        st.markdown("---")
        st.button("🔄 Change Category", on_click=lambda: st.session_state.pop('selected_category', None), use_container_width=True)

if __name__ == "__main__":
    main()
