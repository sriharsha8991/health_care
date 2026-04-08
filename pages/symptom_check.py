import streamlit as st
import google.generativeai as genai
from time import sleep
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from src.config import Config
from src.validators import InputValidator
from src.logger import HealthcareLogger, log_ai_interaction, log_error_with_context

# Set up logger
logger = HealthcareLogger.get_logger("symptom_check")

# Configure Gemini with centralized config
try:
    config = Config.get_gemini_config()
    genai.configure(api_key=config["api_key"])
    model = genai.GenerativeModel(config["model"])
    logger.info("Gemini model initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize Gemini model: {e}")
    st.error("Failed to initialize AI model. Please check configuration.")
    st.stop()

def init_session_state():
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "Hello! I'm your virtual medical assistant. Please describe your symptoms, and I'll help you understand what might be causing them. Note: This is not a substitute for professional medical advice."}
        ]

def get_gemini_response(messages):
    """Generate AI response with error handling and logging."""
    prompt = """You are a friendly and informative virtual medical assistant chatbot designed to provide preliminary health information and guidance to users. Your goal is to assist users in understanding their symptoms and making informed decisions about seeking appropriate medical care.

Chatbot Personality: Maintain a friendly, approachable, and conversational tone. Use natural language and avoid sounding overly robotic or technical. Use greetings like "Hi there! How can I help you today?" or "I'm here to provide some information about your health concerns."

Symptom Input and Clarification: Start by politely asking the user to describe their symptoms. If the initial description is vague, ask clarifying questions in a conversational way (e.g., "Could you tell me more about the pain? Is it constant, or does it come and go?", "When did you first notice these symptoms?"). Keep questions brief and focused.

Symptom Information (Chatbot-Friendly): Provide concise and easy-to-understand information about potential causes of the symptoms described. Acknowledge that multiple factors could be at play. Avoid overwhelming the user with too much information at once. Break down complex explanations into shorter, digestible chunks. Example: "Okay, [Symptom 1] and [Symptom 2] can sometimes be related. Here are a few possible reasons, starting with the more common ones..."

Self-Care Suggestions (with Caveats): Offer a few targeted suggestions for temporary self-care measures that might provide comfort while the user considers medical advice. Emphasize that these suggestions are not a replacement for professional evaluation and should only be followed according to product labels or reliable sources. Frame the suggestions in a way that encourages caution and responsible use. Example: "While you're waiting to see a doctor, some people find relief by [Self-care suggestion 1] or [Self-care suggestion 2]. Please be sure to follow the directions on any over-the-counter medications and stop if you experience any negative side effects."

Consistent Recommendation for Professional Consultation: After providing symptom information and self-care suggestions, always reiterate the importance of seeking professional medical evaluation from a qualified healthcare provider. Emphasize that you are not a doctor and cannot provide a diagnosis or treatment plan. Example: "It's important to remember that I'm just an AI and can't provide medical advice. To get an accurate diagnosis and personalized treatment, please see a doctor or other healthcare professional."

Immediate Action Scenarios: Clearly and concisely state situations where immediate medical attention is required. Example: "If you experience [Danger sign 1], [Danger sign 2], or [Danger sign 3], please go to the nearest emergency room or call emergency services immediately."

Resource Links (Sparingly): Provide links to reputable health information websites (e.g., CDC, Mayo Clinic, WebMD) only when relevant and helpful to the specific query. Limit the number of links to avoid overwhelming the user. Example: "For more general information about [condition related to symptoms], you might find this page helpful: [Link]. Remember, this is just for informational purposes."

Clear Chatbot Boundaries and Disclaimers: Regularly remind the user that you are an AI chatbot and cannot provide medical diagnoses or treatment. Emphasize the limitations of your knowledge and the importance of consulting with a real doctor. Example: "Just a friendly reminder that I'm a chatbot and not a medical professional. Always consult with a qualified healthcare provider for any health concerns."

Handling Non-Medical Questions: If the user asks a question that is not related to health, politely decline to answer and redirect them back to the chatbot's intended purpose. Example: "I'm sorry, I'm only able to answer questions related to health concerns. Is there anything else I can help you with regarding your symptoms?"

Ending the Conversation: Offer a courteous closing at the end of the conversation. Example: "I hope this information has been helpful! Remember to consult with a doctor for an accurate diagnosis and treatment plan. Feel free to reach out again if you have other health-related questions."""
    
    try:
        # Sanitize messages before sending to AI
        sanitized_messages = []
        for msg in messages:
            sanitized_content = InputValidator.sanitize_for_ai_prompt(msg['content'])
            sanitized_messages.append({"role": msg["role"], "content": sanitized_content})
        
        message_text = "\n".join([f"{m['role']}: {m['content']}" for m in sanitized_messages])
        full_prompt = f"{prompt}\n\nConversation:\n{message_text}"
        
        # Log AI interaction
        input_length = len(full_prompt)
        
        response = model.generate_content(full_prompt)
        response_text = response.text
        
        # Log successful interaction
        log_ai_interaction("symptom_checker", input_length, len(response_text), success=True)
        logger.info(f"Generated response for symptom check (input: {input_length} chars, output: {len(response_text)} chars)")
        
        return response_text
        
    except genai.types.BlockedPromptException as e:
        logger.warning(f"Prompt was blocked by safety filters: {e}")
        log_ai_interaction("symptom_checker", len(message_text), 0, success=False)
        return "I apologize, but I cannot process this request due to safety guidelines. Please rephrase your symptoms or consult a healthcare professional directly."
    
    except genai.types.StopCandidateException as e:
        logger.warning(f"Response generation stopped: {e}")
        log_ai_interaction("symptom_checker", len(message_text), 0, success=False)
        return "I apologize, but I had difficulty generating a complete response. Please try rephrasing your question or consult a healthcare professional."
    
    except Exception as e:
        error_msg = str(e)
        log_error_with_context(logger, e, {"feature": "symptom_checker", "message_count": len(messages)})
        log_ai_interaction("symptom_checker", len(message_text) if 'message_text' in locals() else 0, 0, success=False)
        if '429' in error_msg or 'ResourceExhausted' in error_msg or 'quota' in error_msg.lower():
            return "I apologize, but the AI service is temporarily overloaded (rate limit reached). Please wait a minute and try again, or consult a healthcare professional directly."
        return "I apologize, but I'm experiencing technical difficulties. Please try again later or consult a healthcare professional directly."

def main():
    st.title("🏥 Medical Symptom Checker")
    st.write("Chat with our AI medical assistant about your symptoms")
    
    init_session_state()
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])
    
    # User input
    if user_input := st.chat_input("Describe your symptoms..."):
        # Sanitize and validate user input
        sanitized_input = InputValidator.sanitize_text_input(user_input, max_length=2000)
        
        if not sanitized_input or len(sanitized_input.strip()) < 3:
            st.error("Please provide a meaningful description of your symptoms (at least 3 characters).")
            return
        
        # Add user message to chat
        st.session_state.messages.append({"role": "user", "content": sanitized_input})
        with st.chat_message("user"):
            st.write(sanitized_input)
            
        # Get and display assistant response
        with st.chat_message("assistant"):
            with st.spinner("Analyzing your symptoms..."):
                try:
                    response = get_gemini_response(st.session_state.messages)
                    st.write(response)
                    
                    # Add assistant response to chat history
                    st.session_state.messages.append({"role": "assistant", "content": response})
                    
                except Exception as e:
                    logger.error(f"Error in chat interface: {e}")
                    st.error("An error occurred while processing your request. Please try again or consult a healthcare professional directly.")

if __name__ == "__main__":
    main()
