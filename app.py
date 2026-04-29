import streamlit as st
import requests
import json
import time

# Page Configuration
st.set_page_config(
    page_title="SawitPRO | OCR Document Parser",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Premium Look
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }

    /* Modern Button Styling */
    div.stButton > button:first-child {
        background: linear-gradient(90deg, #2E7D32 0%, #43A047 100%);
        color: white;
        border-radius: 12px;
        padding: 0.6rem 2rem;
        font-weight: 600;
        border: none;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(46, 125, 50, 0.2);
        width: 100%;
    }

    div.stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(46, 125, 50, 0.3);
        background: linear-gradient(90deg, #1B5E20 0%, #2E7D32 100%);
        color: white;
        border: none;
    }

    /* Target Streamlit's native container for the card look */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background: rgba(128, 128, 128, 0.05);
        backdrop-filter: blur(10px);
        padding: 1rem;
        border-radius: 24px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        margin-bottom: 2rem;
    }

    [data-testid="stVerticalBlockBorderWrapper"] > div {
        padding: 1rem;
    }

    /* JSON Output Styling */
    .json-output {
        background-color: #0E1117;
        color: #d4d4d4;
        padding: 1.5rem;
        border-radius: 15px;
        font-family: 'Fira Code', monospace;
        font-size: 0.9rem;
        border-left: 5px solid #43A047;
    }

    /* Header Styling */
    .header-title {
        background: linear-gradient(90deg, #2E7D32, #66BB6A);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 3.5rem;
        margin-bottom: 0.1rem;
    }
    
    .header-subtitle {
        font-weight: 400;
        font-size: 1.2rem;
        margin-bottom: 2rem;
        opacity: 0.8;
    }

    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        border-right: 1px solid rgba(128, 128, 128, 0.1);
    }
</style>
""", unsafe_allow_html=True)

# API Constants
API_BASE_URL = "https://tbs-ocr.sawitpro.id"
PARSE_URL = f"{API_BASE_URL}/parse_document"
AUTH_TOKEN = "sp_ocr_9f2e7a3b1c5d4e8f6023"

def check_health():
    try:
        response = requests.get(API_BASE_URL, timeout=5)
        if response.status_code == 200:
            return True, response.text
        return False, f"Status Code: {response.status_code}"
    except Exception as e:
        return False, str(e)

# Sidebar for Health Check and Info
with st.sidebar:
    st.markdown("<br>", unsafe_allow_html=True)
    # Using a placeholder image or SawitPRO logo if available
    st.markdown("### document parser API test")
    st.markdown("---")
    
    st.subheader("📡 System Status")
    is_healthy, message = check_health()
    if is_healthy:
        st.success("API Online")
        st.caption(f"Server says: '{message}'")
    else:
        st.error("API Offline")
        st.caption(f"Reason: {message}")
    
    st.markdown("---")
    st.markdown("### 📄 Supported Files")
    st.write("- Images (JPG, PNG)")
    st.write("- Documents (PDF)")
    st.write("- Data (XLSX, CSV)")
    
    st.markdown("---")
    st.caption("v1.0.0 | AI Logic Core")

# Main Interface
st.markdown('<h1 class="header-title">Document Parser</h1>', unsafe_allow_html=True)
st.markdown('<p class="header-subtitle">Extract structured data from palm oil documents with high precision.</p>', unsafe_allow_html=True)

col1, col2 = st.columns([1, 1.2], gap="large")

with col1:
    with st.container(border=True):
        st.subheader("📤 File Upload")
        uploaded_files = st.file_uploader(
            "Drop your documents here", 
            type=["jpg", "jpeg", "png", "pdf", "xlsx", "csv"],
            accept_multiple_files=True,
            help="Select multiple files to process them simultaneously."
        )
        
        if uploaded_files:
            st.markdown(f"**Selected Files ({len(uploaded_files)})**")
            for file in uploaded_files:
                with st.expander(f"📄 {file.name}"):
                    st.write(f"Size: {file.size / 1024:.2f} KB")
                    st.write(f"Type: {file.type}")
                
        process_btn = st.button("Run")

with col2:
    with st.container(border=True):
        st.subheader("🔍 Extraction Result")
        
        if process_btn:
            if not uploaded_files:
                st.warning("Please upload documents before processing.")
            else:
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                try:
                    status_text.text("Preparing files...")
                    progress_bar.progress(20)
                    
                    # Prepare the files for multipart form-data
                    files_to_send = []
                    for uploaded_file in uploaded_files:
                        files_to_send.append(
                            ("files", (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type))
                        )
                    
                    headers = {
                        "Authorization": AUTH_TOKEN
                    }
                    
                    status_text.text("Connecting to SawitPRO AI Server...")
                    progress_bar.progress(50)
                    
                    start_time = time.time()
                    response = requests.post(
                        PARSE_URL,
                        headers=headers,
                        files=files_to_send
                    )
                    end_time = time.time()
                    
                    progress_bar.progress(100)
                    
                    if response.status_code == 200:
                        status_text.text(f"Success! Processed in {end_time - start_time:.2f}s")
                        result_json = response.json()
                        
                        st.success("Data successfully extracted!")
                        st.json(result_json)
                        
                        st.download_button(
                            label="📥 Download JSON Results",
                            data=json.dumps(result_json, indent=4),
                            file_name="parsing_results.json",
                            mime="application/json",
                            use_container_width=True
                        )
                    else:
                        status_text.text("Error occurred.")
                        st.error(f"API Error ({response.status_code})")
                        with st.expander("Show Error Details"):
                            st.write(response.text)
                            
                except Exception as e:
                    status_text.text("System Failure.")
                    st.error(f"Connection Error: {str(e)}")
        else:
            st.info("Uploaded documents will be analyzed here.")

# Footer Design
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown("""
<div style='text-align: center; opacity: 0.6; border-top: 1px solid rgba(128, 128, 128, 0.2); padding-top: 20px;'>
    <small>© 2024 SawitPRO AI Division | Advanced Document Intelligence</small>
</div>
""", unsafe_allow_html=True)
