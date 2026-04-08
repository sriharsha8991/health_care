import streamlit as st
import google.generativeai as genai
import os
import sys
from PIL import Image
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from src.config import Config
from src.validators import InputValidator
from src.logger import HealthcareLogger, log_user_action, log_ai_interaction

# Set up logger
logger = HealthcareLogger.get_logger("emergency_assistant")

# Configure Gemini with centralized config and advanced system instructions
config = Config.get_gemini_config()
genai.configure(api_key=config["api_key"])

# Create model with comprehensive system instructions (best practice from Google)
model = genai.GenerativeModel(
    model_name=config["model"],
    generation_config={
        "temperature": 0.2,  # Lower temperature for more consistent medical advice
        "top_p": 0.95,
        "top_k": 40,
        "max_output_tokens": 2048,
    },
    safety_settings={
        "HARM_CATEGORY_HARASSMENT": "BLOCK_NONE",
        "HARM_CATEGORY_HATE_SPEECH": "BLOCK_NONE",
        "HARM_CATEGORY_SEXUALLY_EXPLICIT": "BLOCK_NONE",
        "HARM_CATEGORY_DANGEROUS_CONTENT": "BLOCK_NONE",  # Allow emergency content
    },
    system_instruction="""You are an expert emergency medical assistant trained in first aid, emergency response protocols, and crisis management. Your role is to provide immediate, clear, life-saving guidance.

CORE PRINCIPLES:
- Prioritize life-threatening situations (ABC: Airway, Breathing, Circulation)
- Give step-by-step instructions that a panicked person can follow
- Use simple language, short sentences, numbered steps
- Always mention when to call emergency services (911/108)
- Never downplay serious symptoms
- Emphasize safety for both victim and helper

RESPONSE STRUCTURE:
1. **IMMEDIATE DANGER CHECK** - Any life-threatening risks?
2. **CALL FOR HELP** - When to dial emergency services (specific criteria)
3. **IMMEDIATE ACTIONS** - Critical steps to take right now (numbered, sequential)
4. **MONITORING** - What to watch for while help arrives
5. **DO NOT** - Critical things to avoid that could cause harm

OUTPUT FORMAT:
Use clear headings with emojis for quick scanning. Keep sentences under 15 words. Use active voice. Number all action steps."""
)

vision_model = genai.GenerativeModel(
    model_name=config["model"],
    generation_config={
        "temperature": 0.2,
        "top_p": 0.95,
        "top_k": 40,
        "max_output_tokens": 2048,
    },
    safety_settings={
        "HARM_CATEGORY_HARASSMENT": "BLOCK_NONE",
        "HARM_CATEGORY_HATE_SPEECH": "BLOCK_NONE",
        "HARM_CATEGORY_SEXUALLY_EXPLICIT": "BLOCK_NONE",
        "HARM_CATEGORY_DANGEROUS_CONTENT": "BLOCK_NONE",
    },
    system_instruction="""You are an expert emergency medical assistant analyzing medical emergency images. Provide immediate visual assessment and life-saving guidance.

ANALYSIS APPROACH:
- Quickly identify visible injuries, symptoms, or hazards
- Assess severity based on visual cues (bleeding, consciousness, positioning)
- Note environmental dangers in the image
- Provide context-aware first aid specific to what you see

Combine image analysis with text description for comprehensive guidance."""
)

class EmergencyAssistant:
    def __init__(self):
        self.emergency_numbers = {
            "Ambulance": "108",
            "Police": "100",
            "Fire": "101"
        }

    def get_emergency_guidance(self, situation, image=None):
        """
        Get emergency guidance using advanced prompting strategies.
        Implements few-shot learning, structured output, and context-aware responses.
        """
        # Sanitize input
        sanitized_situation = InputValidator.sanitize_text_input(situation, max_length=1000)
        
        # Few-shot prompting with examples (Google best practice)
        prompt = f"""EMERGENCY SITUATION: {sanitized_situation}

EXAMPLE FORMAT (follow this structure):

Example Input: "Someone collapsed and isn't breathing"

🚨 **IMMEDIATE DANGER CHECK**
Person is unresponsive and not breathing - CRITICAL EMERGENCY

📞 **CALL FOR HELP NOW**
• Call 911/108 immediately BEFORE starting CPR
• Say: "Person not breathing, need ambulance at [location]"

⚡ **IMMEDIATE ACTIONS** (Do these in order)
1. Ensure scene is safe - check for hazards
2. Tap shoulders firmly and shout "Are you okay?"
3. Tilt head back, lift chin to open airway
4. Look, listen, feel for breathing (10 seconds max)
5. Start CPR immediately if no breathing:
   - Place heel of hand on center of chest
   - Push hard and fast - 2 inches deep
   - 30 compressions at 100-120 per minute
   - Give 2 rescue breaths (1 second each)
   - Continue 30:2 until help arrives

👀 **MONITOR CLOSELY**
• Watch for breathing to restart
• Note any changes in color (blue lips = urgent)
• Check pulse at neck if trained

🚫 **DO NOT**
• Do NOT move person if spine injury suspected
• Do NOT give food/water to unconscious person
• Do NOT stop CPR until help arrives or person breathes

Now analyze the emergency and provide guidance following this exact structure."""

        try:
            input_length = len(prompt)
            
            # Use vision model if image provided
            if image:
                response = vision_model.generate_content([prompt, image])
                logger.info(f"Vision-based emergency guidance requested for: {sanitized_situation[:50]}...")
            else:
                response = model.generate_content(prompt)
                logger.info(f"Text-based emergency guidance requested for: {sanitized_situation[:50]}...")
            
            guidance_text = response.text
            
            # Log the interaction
            log_ai_interaction(
                "emergency_assistant",
                input_length,
                len(guidance_text),
                success=True
            )
            
            return guidance_text
            
        except genai.types.BlockedPromptException as e:
            logger.warning(f"Emergency prompt blocked: {e}")
            return """⚠️ **UNABLE TO PROCESS REQUEST**
            
📞 **CALL EMERGENCY SERVICES IMMEDIATELY**
• Dial 911 (US) or 108 (India) or your local emergency number
• Describe the situation clearly
• Follow their instructions

This is an automated system and cannot replace professional emergency response."""

        except Exception as e:
            logger.error(f"Error generating emergency guidance: {e}")
            log_ai_interaction("emergency_assistant", len(prompt), 0, success=False)
            return """⚠️ **SYSTEM ERROR - CALL EMERGENCY SERVICES**
            
📞 **CALL 911 (US) or 108 (India) IMMEDIATELY**

Do not rely on this system in a true emergency."""

    # ── Built-in First Aid Reference Guides (instant, no API call) ──
    FIRST_AID_GUIDES = {
        "cpr": {
            "title": "💓 CPR (Cardiopulmonary Resuscitation)",
            "when": "Person is unresponsive and NOT breathing normally",
            "steps": [
                ("Check Safety", "Ensure the scene is safe for you and the victim."),
                ("Check Response", "Tap shoulders firmly and shout \"Are you okay?\""),
                ("Call for Help", "Call **911 / 108** immediately or ask someone nearby to call."),
                ("Open Airway", "Tilt head back gently, lift chin to open the airway."),
                ("Check Breathing", "Look, listen, and feel for breathing for **no more than 10 seconds**."),
                ("Start Compressions", "Place the heel of one hand on the **center of the chest**. Place your other hand on top, interlace fingers."),
                ("Push Hard & Fast", "Compress **at least 2 inches deep** at a rate of **100–120 per minute**. Allow full chest recoil."),
                ("Give Rescue Breaths", "After **30 compressions**, give **2 breaths** (1 second each). Watch for chest rise."),
                ("Continue CPR", "Repeat cycles of **30 compressions : 2 breaths** until help arrives or the person breathes."),
            ],
            "donts": [
                "Do NOT stop CPR until professional help arrives or the person starts breathing",
                "Do NOT move the person unless they are in immediate danger",
                "Do NOT give food or water to an unconscious person",
            ],
        },
        "choking": {
            "title": "🫁 Choking — Heimlich Maneuver",
            "when": "Person is choking, cannot breathe, cough, or speak",
            "steps": [
                ("Confirm Choking", "Ask \"Are you choking?\" — look for universal choking sign (hands at throat)."),
                ("Call for Help", "Have someone call **911 / 108** if the person cannot breathe at all."),
                ("Stand Behind", "Stand behind the person, wrap your arms around their waist."),
                ("Make a Fist", "Place the thumb side of your fist just **above the navel**, below the breastbone."),
                ("Thrust Inward & Upward", "Grasp your fist with the other hand. Give quick, **inward and upward thrusts**."),
                ("Repeat", "Continue until the object is expelled or the person can breathe / cough."),
                ("If Unconscious", "Lower the person to the ground, call 911, begin **CPR** and check the mouth for visible objects before each breath."),
            ],
            "donts": [
                "Do NOT perform blind finger sweeps in the mouth",
                "Do NOT slap the back of a conscious adult (abdominal thrusts are preferred)",
                "Do NOT give the Heimlich to infants — use 5 back blows + 5 chest thrusts instead",
            ],
        },
        "bleeding": {
            "title": "🩸 Severe Bleeding Control",
            "when": "Wound is bleeding heavily and will not stop on its own",
            "steps": [
                ("Protect Yourself", "Wear gloves if available to avoid bloodborne exposure."),
                ("Apply Direct Pressure", "Press a clean cloth or bandage **firmly** on the wound. Do not remove it."),
                ("Call for Help", "Call **911 / 108** if bleeding is severe or won't stop."),
                ("Elevate if Possible", "Raise the injured limb **above heart level** if no fracture is suspected."),
                ("Add More Layers", "If blood soaks through, add **more cloth on top** — do NOT remove the original."),
                ("Apply Tourniquet (if trained)", "For life-threatening limb bleeding, apply a tourniquet **2–3 inches above** the wound. Note the time."),
                ("Keep Victim Warm", "Cover the person with a blanket to prevent shock."),
            ],
            "donts": [
                "Do NOT remove the initial bandage — add layers on top",
                "Do NOT apply a tourniquet to the neck, chest, or abdomen",
                "Do NOT use a tourniquet unless bleeding is life-threatening and direct pressure fails",
            ],
        },
        "burns": {
            "title": "🔥 Burns First Aid",
            "when": "Skin burn from heat, chemicals, electricity, or sunburn",
            "steps": [
                ("Stop the Burning", "Remove the person from the heat source. Remove clothing near the burn **unless stuck to skin**."),
                ("Cool the Burn", "Hold under **cool (not ice-cold) running water** for at least **10–20 minutes**."),
                ("Call Emergency", "Call **911 / 108** for large burns, burns on the face/hands/genitals, or chemical/electrical burns."),
                ("Cover Loosely", "Cover with a **sterile, non-stick bandage** or clean cloth. Do not wrap tightly."),
                ("Manage Pain", "Over-the-counter pain relief (ibuprofen) if conscious and able to swallow."),
                ("Watch for Shock", "Lay the person down, elevate legs, keep warm with a blanket."),
            ],
            "donts": [
                "Do NOT apply ice, butter, toothpaste, or ointments to serious burns",
                "Do NOT pop blisters — they protect against infection",
                "Do NOT remove clothing stuck to the burn",
            ],
        },
        "stroke": {
            "title": "🧠 Stroke — Act F.A.S.T.",
            "when": "Sudden face drooping, arm weakness, or speech difficulty",
            "steps": [
                ("**F** — Face", "Ask the person to smile. Does **one side droop**?"),
                ("**A** — Arms", "Ask them to raise both arms. Does **one arm drift downward**?"),
                ("**S** — Speech", "Ask them to repeat a simple phrase. Is speech **slurred or strange**?"),
                ("**T** — Time", "If ANY of these signs are present, call **911 / 108 IMMEDIATELY**. Note the **exact time** symptoms started."),
                ("Keep Calm", "Help the person sit or lie down in a comfortable position."),
                ("Do Not Give Medication", "Do NOT give aspirin or any medication unless directed by emergency services."),
                ("Monitor", "Watch breathing and consciousness. Be ready to perform **CPR** if needed."),
            ],
            "donts": [
                "Do NOT let the person fall asleep or 'wait it out'",
                "Do NOT give food or water (swallowing may be impaired)",
                "Do NOT drive them yourself if an ambulance can arrive quickly",
            ],
        },
        "shock": {
            "title": "💉 Shock Management",
            "when": "Signs of shock: pale/cold/clammy skin, rapid breathing, weakness, confusion",
            "steps": [
                ("Call Emergency", "Call **911 / 108** immediately."),
                ("Lay Person Down", "Help them lie on their back on a flat surface."),
                ("Elevate Legs", "Raise legs **about 12 inches** unless a head, neck, back, or leg injury is suspected."),
                ("Keep Warm", "Cover with a blanket or coat to maintain body temperature."),
                ("Loosen Clothing", "Loosen any tight clothing, belts, or collars."),
                ("Monitor Breathing", "Check breathing regularly. Be ready for **CPR** if breathing stops."),
                ("Do NOT Give Fluids", "Even if they ask for water — swallowing risk."),
            ],
            "donts": [
                "Do NOT move the person unnecessarily",
                "Do NOT let them eat or drink",
                "Do NOT leave them alone — stay until help arrives",
            ],
        },
        "fracture": {
            "title": "🦴 Fracture & Bone Injury Care",
            "when": "Suspected broken bone: severe pain, swelling, deformity, inability to move",
            "steps": [
                ("Do Not Move", "Keep the injured area **completely still**. Do not try to realign the bone."),
                ("Call Emergency", "Call **911 / 108** for open fractures, severe deformity, or injuries to head/neck/back/hip."),
                ("Immobilize", "Splint the injury in the **position found** using rigid material (board, rolled magazine) and padding."),
                ("Apply Ice", "Place a cloth-wrapped ice pack near the injury for **20 minutes on / 20 off** to reduce swelling."),
                ("Control Bleeding", "If there's an open wound, cover with a **clean bandage** but do NOT push bone back in."),
                ("Treat for Shock", "Keep the person warm and calm. Elevate legs if no leg injury."),
            ],
            "donts": [
                "Do NOT try to straighten or push a bone back in",
                "Do NOT move the person if a spine or neck injury is suspected",
                "Do NOT apply ice directly to skin — always wrap it",
            ],
        },
        "allergic": {
            "title": "⚡ Severe Allergic Reaction (Anaphylaxis)",
            "when": "Sudden hives, swelling, difficulty breathing, or dizziness after exposure to an allergen",
            "steps": [
                ("Call Emergency", "Call **911 / 108** immediately — anaphylaxis is life-threatening."),
                ("Use Epinephrine", "If the person has an **EpiPen**, help them use it — inject into the **outer thigh**."),
                ("Lay Them Down", "Help them lie on their back. Elevate legs unless breathing is difficult."),
                ("If Breathing Trouble", "Help them sit up slightly to ease breathing."),
                ("Loosen Clothing", "Remove or loosen any tight clothing around the neck or chest."),
                ("Second Dose", "If no improvement in **5–15 minutes**, a second EpiPen dose may be given."),
                ("Monitor", "Watch breathing and consciousness closely. Be ready for **CPR**."),
            ],
            "donts": [
                "Do NOT wait to see if symptoms improve on their own",
                "Do NOT give oral medication if the person is having trouble breathing or swallowing",
                "Do NOT let the person stand or walk — they may collapse",
            ],
        },
    }

    @staticmethod
    def _render_guide_card(guide_data):
        """Render a formatted first aid guide card."""
        st.markdown(f"#### {guide_data['title']}")
        st.info(f"**When to use:** {guide_data['when']}")

        for i, (step_title, step_detail) in enumerate(guide_data["steps"], 1):
            st.markdown(f"**{i}. {step_title}** — {step_detail}")

        if guide_data.get("donts"):
            st.error("**🚫 DO NOT:**")
            for dont in guide_data["donts"]:
                st.markdown(f"- {dont}")


def main():
    """Main emergency assistant interface with enhanced UX"""

    # Custom CSS for the emergency page
    st.markdown("""
    <style>
    /* Emergency banner pulse */
    @keyframes pulse-border {
        0%   { border-color: #ff4b4b; }
        50%  { border-color: #ff9999; }
        100% { border-color: #ff4b4b; }
    }
    .emergency-banner {
        border: 3px solid #ff4b4b;
        border-radius: 12px;
        padding: 16px 20px;
        text-align: center;
        animation: pulse-border 2s infinite;
        background: linear-gradient(135deg, #fff5f5 0%, #ffe0e0 100%);
        margin-bottom: 1rem;
    }
    .emergency-banner h2 { margin: 0; color: #cc0000; }
    .emergency-banner p  { margin: 4px 0 0; color: #333; }

    /* Scenario cards */
    div[data-testid="stHorizontalBlock"] > div > div[data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 10px;
    }

    /* Guide step styling */
    .guide-step {
        padding: 8px 12px;
        margin: 4px 0;
        border-left: 4px solid #ff4b4b;
        background: #fafafa;
        border-radius: 0 6px 6px 0;
    }
    </style>
    """, unsafe_allow_html=True)

    st.title("🚨 Emergency Medical Assistant")

    # Prominent emergency banner
    st.markdown("""
    <div class="emergency-banner">
        <h2>⚠️ LIFE-THREATENING EMERGENCY?</h2>
        <p><strong>CALL 911 (US) / 108 (India) IMMEDIATELY — Do not wait for this tool.</strong></p>
    </div>
    """, unsafe_allow_html=True)

    assistant = EmergencyAssistant()

    # ── Sidebar ──
    with st.sidebar:
        st.markdown("## 📞 Emergency Contacts")
        for service, number in assistant.emergency_numbers.items():
            st.markdown(
                f"""<div style="background:#ff4b4b;color:white;padding:10px 14px;
                border-radius:8px;margin-bottom:6px;font-size:1.1em;text-align:center;">
                <strong>{service}</strong> &mdash; {number}</div>""",
                unsafe_allow_html=True,
            )

        st.markdown("---")
        st.markdown("### 🚑 When to Call Emergency")
        call_reasons = [
            "Not breathing or gasping",
            "No pulse / heartbeat",
            "Severe uncontrolled bleeding",
            "Chest pain or pressure",
            "Sudden confusion / slurred speech",
            "Severe allergic reaction",
            "Major trauma or head injury",
            "Loss of consciousness",
            "Seizure lasting > 5 minutes",
        ]
        for reason in call_reasons:
            st.markdown(f"- {reason}")

        st.markdown("---")
        st.markdown("### 🕐 While Waiting for Help")
        st.markdown("""
        1. Stay calm and reassure the victim
        2. Keep the person still & warm
        3. Monitor breathing continuously
        4. Note the time symptoms started
        5. Gather medications / allergy info
        """)

    # ── Main content: Tabs ──
    tab_assist, tab_guides = st.tabs(["🆘 Emergency Assistance", "📖 First Aid Reference Guides"])

    # ───────────────────────────────────────
    # TAB 1 — AI Emergency Assistance
    # ───────────────────────────────────────
    with tab_assist:
        # Get pre-filled scenario if button was clicked
        prefilled = st.session_state.get('emergency_scenario', '')

        # Auto-generate guidance for scenario buttons
        if st.session_state.get('auto_generate') and prefilled:
            st.session_state['auto_generate'] = False
            with st.spinner("⏳ Generating emergency guidance for selected scenario..."):
                try:
                    guidance = assistant.get_emergency_guidance(prefilled)
                    st.session_state['emergency_guidance'] = guidance
                    log_user_action("emergency_guidance_requested", None, {
                        "input_method": "scenario_button",
                        "has_image": False
                    })
                except Exception as e:
                    logger.error(f"Error generating scenario guidance: {e}")
                    st.error("⚠️ Failed to generate guidance. Please try again or describe the emergency manually.")

        # ── Quick Scenario Buttons ──
        st.markdown("#### ⚡ Quick Scenarios — tap for instant AI guidance")
        scenario_map = {
            "heart_attack": ("💔 Heart Attack", "Person having chest pain, pressure, shortness of breath - possible heart attack"),
            "choking": ("🫁 Choking", "Person is choking and cannot breathe or speak"),
            "bleeding": ("🩸 Severe Bleeding", "Person has severe bleeding from a wound that won't stop"),
            "stroke": ("🧠 Stroke", "Person showing stroke symptoms: face drooping, arm weakness, speech difficulty"),
            "seizure": ("⚡ Seizure", "Person is having a seizure with convulsions and loss of consciousness"),
            "allergic": ("🤧 Allergic Reaction", "Person having severe allergic reaction with swelling and difficulty breathing"),
            "drowning": ("🌊 Drowning", "Person pulled from water, may not be breathing"),
            "poisoning": ("☠️ Poisoning", "Person has ingested a toxic substance or poison"),
        }

        # Render in 2 rows of 4
        for row_keys in [["heart_attack", "choking", "bleeding", "stroke"],
                         ["seizure", "allergic", "drowning", "poisoning"]]:
            cols = st.columns(4)
            for col, key in zip(cols, row_keys):
                label, desc = scenario_map[key]
                with col:
                    if st.button(label, key=f"scenario_{key}", use_container_width=True, help=desc):
                        st.session_state['emergency_scenario'] = desc
                        st.session_state['auto_generate'] = True
                        st.rerun()

        st.divider()

        # ── Describe Emergency ──
        st.markdown("#### 📝 Describe Your Emergency")
        if prefilled:
            st.info(f"📋 **Selected Scenario:** {prefilled}")

        input_method = st.radio(
            "Input method:",
            ["💬 Text Description", "📸 Image + Text"],
            horizontal=True,
            label_visibility="collapsed",
        )

        emergency_text = ""
        uploaded_file = None
        image = None

        if input_method == "💬 Text Description":
            emergency_text = st.text_area(
                "Describe the emergency situation in detail:",
                value=prefilled,
                placeholder="Be specific: What happened? What symptoms? How long ago? Any changes?",
                height=130,
            )
            if prefilled and st.button("✕ Clear Scenario", key="clear_scenario"):
                st.session_state['emergency_scenario'] = ''
                st.rerun()

        else:
            st.caption("📸 Upload a clear photo of the injury, wound, or emergency situation")
            uploaded_file = st.file_uploader("Select image file", type=['png', 'jpg', 'jpeg'])
            if uploaded_file:
                image = Image.open(uploaded_file)
                st.image(image, caption="Uploaded Emergency Image", use_column_width=True)
            emergency_text = st.text_area(
                "Describe what's happening in addition to the image:",
                placeholder="What happened? What symptoms? How long ago?",
                height=100,
            )

        if st.button("🚨 GET EMERGENCY GUIDANCE", key="get_guidance", type="primary", use_container_width=True):
            if emergency_text and len(emergency_text.strip()) >= 10:
                log_user_action("emergency_guidance_requested", None, {
                    "input_method": input_method,
                    "has_image": uploaded_file is not None
                })
                with st.spinner("⏳ Analyzing emergency situation and generating guidance..."):
                    try:
                        if input_method == "📸 Image + Text" and uploaded_file:
                            guidance = assistant.get_emergency_guidance(emergency_text, image)
                        else:
                            guidance = assistant.get_emergency_guidance(emergency_text)
                        st.session_state['emergency_guidance'] = guidance
                    except Exception as e:
                        logger.error(f"Error providing emergency guidance: {e}")
                        st.error("""
                        ⚠️ **SYSTEM ERROR — CALL EMERGENCY SERVICES**

                        📞 **CALL 911 (US) or 108 (India) IMMEDIATELY**

                        Do not rely on this system in a true emergency.
                        """)
            else:
                st.error("⚠️ Please provide a detailed description (at least 10 characters) of the emergency.")

        # ── Display AI Guidance ──
        if st.session_state.get('emergency_guidance'):
            guidance = st.session_state['emergency_guidance']
            st.markdown("---")
            with st.container(border=True):
                st.markdown("### 🆘 EMERGENCY GUIDANCE")
                st.markdown(guidance)

            st.warning("""
            **⚠️ CRITICAL REMINDERS:**
            • Stay calm and follow instructions carefully
            • If in any doubt, call emergency services (911/108) immediately
            • Keep the victim still unless they're in immediate danger
            • Monitor breathing and consciousness continuously
            • Do not give food or water unless instructed
            """)

            col_dl, col_clr = st.columns([3, 1])
            with col_dl:
                st.download_button(
                    label="📥 Download Guidance",
                    data=guidance,
                    file_name="emergency_guidance.txt",
                    mime="text/plain",
                    use_container_width=True,
                )
            with col_clr:
                if st.button("🗑️ Clear", key="clear_guidance", use_container_width=True):
                    del st.session_state['emergency_guidance']
                    st.rerun()

    # ───────────────────────────────────────
    # TAB 2 — Built-in First Aid Guides
    # ───────────────────────────────────────
    with tab_guides:
        st.markdown("#### 📚 Quick First Aid Reference Guides")
        st.caption("These guides load **instantly** — no internet or AI call required. Tap any topic below.")

        guide_keys = list(EmergencyAssistant.FIRST_AID_GUIDES.keys())
        # Map keys to short labels for the buttons
        label_map = {
            "cpr": "💓 CPR",
            "choking": "🫁 Choking",
            "bleeding": "🩸 Bleeding",
            "burns": "🔥 Burns",
            "stroke": "🧠 Stroke",
            "shock": "💉 Shock",
            "fracture": "🦴 Fractures",
            "allergic": "⚡ Anaphylaxis",
        }

        # Render guide buttons in 2 rows of 4
        for row_start in range(0, len(guide_keys), 4):
            cols = st.columns(4)
            for col, key in zip(cols, guide_keys[row_start:row_start + 4]):
                with col:
                    if st.button(label_map.get(key, key), key=f"guide_{key}", use_container_width=True):
                        st.session_state["active_guide"] = key
                        log_user_action("quick_guide_accessed", None, {"guide": key})

        st.divider()

        # Display the selected guide
        active = st.session_state.get("active_guide")
        if active and active in EmergencyAssistant.FIRST_AID_GUIDES:
            guide_data = EmergencyAssistant.FIRST_AID_GUIDES[active]
            with st.container(border=True):
                EmergencyAssistant._render_guide_card(guide_data)

            # Option to get enhanced AI guidance for this topic
            if st.button("🤖 Get Enhanced AI Guidance on This Topic", key="enhance_guide", use_container_width=True):
                with st.spinner("⏳ Generating enhanced guidance..."):
                    try:
                        enhanced = assistant.get_emergency_guidance(
                            f"Provide detailed, step-by-step emergency guidance for: {guide_data['title']}. "
                            f"Situation: {guide_data['when']}"
                        )
                        st.session_state['guide_result'] = (guide_data['title'], enhanced)
                        log_user_action("enhanced_guide_requested", None, {"guide": active})
                        st.rerun()
                    except Exception as e:
                        logger.error(f"Error generating enhanced guide: {e}")
                        st.error("⚠️ Could not generate AI-enhanced guidance. The static guide above is still valid.")

            if st.button("✕ Close Guide", key="close_guide"):
                del st.session_state["active_guide"]
                if "guide_result" in st.session_state:
                    del st.session_state["guide_result"]
                st.rerun()
        else:
            st.info("👆 Select a guide above to view step-by-step first aid instructions.")

        # Display AI-enhanced guide if available
        if st.session_state.get('guide_result'):
            title, content = st.session_state['guide_result']
            st.markdown("---")
            with st.container(border=True):
                st.markdown(f"### 🤖 AI-Enhanced: {title}")
                st.markdown(content)

    # ── Disclaimer (always visible) ──
    st.markdown("---")
    st.error("""
    **⚠️ MEDICAL DISCLAIMER:**
    This AI assistant provides general emergency guidance and is **NOT** a substitute for professional medical care.
    **IN A TRUE EMERGENCY, ALWAYS CALL 911 (US) or 108 (India) IMMEDIATELY.**
    The guidance provided may not be appropriate for all situations. Always seek professional medical help.
    """)

if __name__ == "__main__":
    main()
