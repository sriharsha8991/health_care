import streamlit as st
import google.generativeai as genai
import tempfile
import fitz  # PyMuPDF
import io
import os
import sys
from PIL import Image
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from src.config import Config

# Configure Gemini with centralized config
config = Config.get_gemini_config()
genai.configure(api_key=config["api_key"])
model = genai.GenerativeModel(config["model"])

def get_lab_interpretation(image_data):
    """Get interpretation from Gemini for lab results."""
    prompt = """You are a medical lab interpreter. Analyze this lab report and provide:
    1. A clear explanation of each test and its normal range
    2. What the patient's results mean in simple terms
    3. Any values that are outside normal ranges and their potential implications
    4. General advice based on the results
    
    Please format your response in a clear, organized way that a patient can understand.
    Important: Always include a disclaimer about consulting healthcare providers."""
    
    response = model.generate_content([prompt, image_data])
    return response.text

def extract_images_from_pdf(pdf_bytes):
    """Extract images from PDF file."""
    images = []
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    
    for page_num in range(len(doc)):
        page = doc.load_page(page_num)
        pix = page.get_pixmap()
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        images.append(img)
    
    return images

def main():
    st.title("🔬 Lab Results Interpreter")
    st.write("Upload your lab results and get a clear explanation of what they mean")
    
    uploaded_file = st.file_uploader(
        "Upload your lab results (Image or PDF)", 
        type=['png', 'jpg', 'jpeg', 'pdf']
    )
    
    if uploaded_file:
        file_type = uploaded_file.type
        
        # Handle image files
        if file_type.startswith('image'):
            # Create tabs for document and interpretation
            doc_tab, interpret_tab = st.tabs(["Document", "Interpretation"])
            
            with doc_tab:
                image = Image.open(uploaded_file)
                st.image(image, caption="Uploaded Lab Results", use_column_width=True)
                analyze_button = st.button("🔍 Analyze Image", key="analyze_image", use_container_width=True)
            
            with interpret_tab:
                if analyze_button:
                    with st.spinner("Analyzing lab results..."):
                        try:
                            interpretation = get_lab_interpretation(image)
                            st.success("Analysis Complete!")
                            st.write(interpretation)
                            st.info("🏥 **Important**: Always consult with your healthcare provider.")
                        except Exception as e:
                            st.error(f"Error analyzing results: {str(e)}")
        
        # Handle PDF files
        elif file_type == 'application/pdf':
            pdf_bytes = uploaded_file.read()
            images = extract_images_from_pdf(pdf_bytes)
            
            if images:
                # Create three main sections using columns
                select_col, preview_col = st.columns([1, 2])
                
                with select_col:
                    st.subheader("Page Selection")
                    st.write(f"Total pages: {len(images)}")
                    
                    # Page selection with select_slider for better UX
                    selected_pages = st.multiselect(
                        "Choose pages to analyze:",
                        options=list(range(1, len(images) + 1)),
                        default=[1],
                        format_func=lambda x: f"Page {x}",
                        key="page_selector"
                    )
                    
                    if selected_pages:
                        analyze_button = st.button(
                            "🔍 Analyze Selected Pages",
                            key="analyze_pdf",
                            use_container_width=True
                        )
                
                with preview_col:
                    # Create tabs for preview and interpretation
                    preview_tab, interpret_tab = st.tabs(["Preview", "Interpretation"])
                    
                    with preview_tab:
                        if selected_pages:
                            for page_num in selected_pages:
                                with st.expander(f"Page {page_num}", expanded=True):
                                    st.image(
                                        images[page_num - 1],
                                        caption=f"Page {page_num}",
                                        use_column_width=True
                                    )
                    
                    with interpret_tab:
                        if analyze_button and selected_pages:
                            with st.spinner("Analyzing selected pages..."):
                                for page_num in selected_pages:
                                    try:
                                        with st.expander(f"Page {page_num} Analysis", expanded=True):
                                            interpretation = get_lab_interpretation(images[page_num - 1])
                                            st.write(interpretation)
                                    except Exception as e:
                                        st.error(f"Error analyzing page {page_num}: {str(e)}")
                                
                                st.info("""
                                🏥 **Important Note**: This interpretation is generated by AI.
                                Always consult with your healthcare provider for medical decisions.
                                """)
    
    # Help section
    with st.expander("ℹ️ How to use this tool", expanded=not uploaded_file):
        st.write("""
        1. **Upload**: Choose a lab report image or PDF
        2. **Select**: For PDFs, choose which pages to analyze
        3. **Preview**: Review the selected pages
        4. **Analyze**: Click the analyze button to get interpretations
        5. **Review**: Check both the original and interpreted results
        
        **Tips**:
        - Use clear, well-lit scans of lab reports
        - Select multiple pages if needed
        - Expand/collapse sections to focus on specific results
        """)

if __name__ == "__main__":
    main()
