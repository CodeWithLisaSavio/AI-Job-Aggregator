import streamlit as st
import base64
import os
import pdfplumber
from src.core_src.extractorRawText import extract_raw_test_from_pdf      # To extract raw text from candidate resume.
from src.core_src.extractStructuredJSON import extract_structured_json_and_embed     # To convert raw text into json format and embedding.

def app():
    # --- PAGE CONFIG ---
    #st.set_page_config(page_title="Resume Viewer (pdfplumber)", layout="wide")

    # --- Function to load local image and convert to base64 ---
    def get_base64_of_image(image_file):
        with open(image_file, "rb") as f:
            data = f.read()
        return base64.b64encode(data).decode()

    # Convert local JobAggregatorLogo.png from data/image folder to base64
    logo_path = os.path.join("data", "image", "JobAggregatorLogo.png")
    logo_base64 = get_base64_of_image(logo_path)

    # --- Header with local logo ---
    st.markdown(f"""
    <div style="background: linear-gradient(90deg, #0078D4, #004578); 
                padding: 5px; border-radius: 8px; display: flex; align-items: center;">
        <img src="data:image/png;base64,{logo_base64}" width="100" style="margin-left: 20px; margin-right: 20px;">
        <div>
            <h1 style="color: white; margin: 0;font-size: 40px; font-weight: 700;">AI Job Aggregator</h1>
            <p style="color: white; margin: 0;font-size: 18px; font-weight: 700;">Hybrid Matching Engine</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.write("Upload Resume")

    # --- Custom CSS for Selectbox + Button ---
    st.markdown("""
        <style>
        div[data-baseweb="select"] {
            max-width: 400px;
        }
        div[data-baseweb="select"] > div {
            color: white !important;              
            background-color: #0078D4 !important;
            font-size: 16px !important;           
            font-family: 'Inter', sans-serif !important;
        }
        div[data-baseweb="select"] ul {
            background-color: #222 !important;   
            color: #00ff00 !important;           
            font-size: 15px !important;
        }
        div.stButton > button {
            background-color: #004578;
            color: white;
            border-radius: 8px;
            font-size: 16px;
            font-family: 'Inter', sans-serif;
            padding: 8px 16px;
            border: 1px solid #0078D4;
        }
        div.stButton > button:hover {
            background-color: #0078D4;
            color: #ffffff;
            border: 1px solid #004578;
        }
        </style>
    """, unsafe_allow_html=True)

    # --- Function to read PDF content using pdfplumber ---
    def read_pdf(file_path):
        text = ""
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            text = f"Error reading {file_path}: {e}"
        return text

    # --- Resume Loader UI ---
    folder_path = "data/resumes"

    if not os.path.exists(folder_path):
        st.error(f"Folder not found: {folder_path}")
        return

    pdf_files = [f for f in os.listdir(folder_path) if f.lower().endswith(".pdf")]

    if not pdf_files:
        st.warning("No PDF files found in the resumes folder.")
        return

    # --- Columns for selectbox and button ---
    col1, col2 = st.columns([2, 3])  # wider selectbox, narrower button

    with col1:
        selected_file = st.selectbox(
            label="Click to Select Resume (PDF | max 10 MB)",
            options=pdf_files,
            label_visibility ="visible",
            index=0,
            format_func=lambda x: f"📄 {x}",
            key="resume_select",
        )

    with col2:
        st.write("")  # blank line to align with selectbox label
        st.write("")
        upload_clicked = st.button("Click to Upload Resume", key="upload_button")

    # --- Handle Upload ---
    if upload_clicked and selected_file:
        file_path = os.path.join(folder_path, selected_file)
        #st.subheader(f"Content of {selected_file}")
        content = read_pdf(file_path)
        #st.text_area("Resume Content", content, height=200) # To display raw extracted resume

        # Save extracted text in session state
        st.session_state["resume_text"] = extract_raw_test_from_pdf(file_path)

        # Function call to extract raw text from resume by calling function "extract_raw_test_from_pdf(pdf_path)"
        # in the file "src.extractorRawText" ( inside src folder)
        extracted_raw_test_from_resume = extract_raw_test_from_pdf(file_path)

        # Save extracted text in session state
        st.session_state["resume_text"] = extract_raw_test_from_pdf(file_path)
        
        print("=== Extracted Raw Text From Resume ===")
        print(extracted_raw_test_from_resume)
        #st.write("Generate Structured Candidate Profile (JSON)")
        #st.write("Generate Vector Embedding of Candidate Profile")
        #generate_vector_embedding_clicked = st.button("Generate Vector Embedding of Candidate")

        # Function call to create Structured Json and embeding by calling function "extract_structured_json_and_embed"
        # in the file "src.extractStructuredJSON" ( inside src folder)
        # extracted_structured_json_and_embed = extract_structured_json_and_embed(st.session_state["resume_text"])


    # Show embedding button only if resume_text exists
    if "resume_text" in st.session_state:
        st.write("Generate Structured JSON and Vector Embedding of Candidate Profile")
        
        generate_vector_embedding_clicked = st.button("Generate Vector Embedding of Candidate", key="embed_button")

        if generate_vector_embedding_clicked:
            st.write("Started Generating Vector Embedding of Candidate Profile ...")
            candidate_json_data, candidate_vector = extract_structured_json_and_embed(st.session_state["resume_text"])

            # Save into session_state so other pages can access
            st.session_state["candidate_json_data"] = candidate_json_data
            st.session_state["candidate_vector"] = candidate_vector
            # To use variable candidate_json_data and candidate_vector in rest of the program assigning
            # session_state(s) are assigning back to orginal variable. So both carry respective session state
            candidate_json_data = st.session_state["candidate_json_data"]
            candidate_vector = st.session_state["candidate_vector"]
            '''
            st.write("=== Structured Json ===")
            st.json(candidate_json_data)
            st.write("=== Embedding Data ===")
            st.write(candidate_vector)
            '''
            # --- Custom CSS for the Blue Grid Style ---
            st.markdown("""
            <style>
                .custom-table {
                    width: 100%;
                    border-collapse: collapse;
                    color: white;
                    margin-bottom: 10px;
                    border-radius: 6px;          /* 👈 Add this */
                    overflow: hidden;            /* 👈 Ensures corners stay rounded */
                }
                .custom-table td {
                    background-color: #0066cc; 
                    padding: 6px 12px;
                    border: 1px solid #ffffff33;
                    font-size: 16px;
                    height: 30px;
                    vertical-align: middle;
                }
                .label-cell {
                    background-color: #003366 !important; 
                    font-weight: bold;
                    width: 30%;
                }
                .section-header {
                    background-color: #003366;
                    color: white;
                    padding: 5px 12px;
                    font-weight: bold;
                    border: 1px solid #ffffff33;
                    margin-bottom: 0px;
                    border-radius: 6px;          /* 👈 Optional: round section headers too */
                }
            </style>
            """, unsafe_allow_html=True)

            '''
            def load_candidate_data():
                """Reads the JSON file from the specific directory path."""
                # Verbatim path: data/json/LLM_candidate_profile_structured_data.json
                file_path = os.path.join("data", "json", "LLM_candidate_profile_structured_data.json")
                
                if not os.path.exists(file_path):
                    st.error(f"File not found at {file_path}")
                    return None

                try:
                    with open(file_path, "r") as f:
                        return json.load(f)
                except Exception as e:
                    st.error(f"Error reading JSON: {e}")
                    return None
            '''
            #def main():

            #data = load_candidate_data()
            data = candidate_json_data
            
            if data:
                # --- SECTION 1: Personal & Professional Header ---
                #col1, col2 = st.columns(2)
                # Define three columns with ratio [2, 3, 1]
                col1, col2, col3 = st.columns([1, 1, 1])
                with col1:
                    st.markdown(f"""
                    <table class="custom-table">
                        <tr><td class="label-cell">Name</td><td>{data.get('full_name', 'N/A')}</td></tr>
                        <tr><td class="label-cell">Phone</td><td>{data.get('contact_info', {}).get('phone', 'N/A')}</td></tr>
                        <tr><td class="label-cell">Location</td><td>{data.get('contact_info', {}).get('current_location', 'N/A')}</td></tr>
                    </table>
                    """, unsafe_allow_html=True)
                    
                with col2:
                    st.markdown(f"""
                    <table class="custom-table">
                        <tr><td class="label-cell">Title</td><td>{data.get('current_role', {}).get('title', 'N/A')}</td></tr>
                        <tr><td class="label-cell">Company</td><td>{data.get('current_role', {}).get('company', 'N/A')}</td></tr>
                        <tr><td class="label-cell">Total Exp</td><td>{data.get('total_years_exp', 'N/A')}</td></tr>
                    </table>
                    """, unsafe_allow_html=True)

                # --- SECTION 2: Top Skills, Expertise, Certifications ---
                c1, c2, c3 = st.columns(3)
                
                with c1:
                    st.markdown('<div class="section-header">Top Skills</div>', unsafe_allow_html=True)
                    skills = data.get('top_skills', [])[:5] 
                    skills_html = "".join([f"<tr><td>{s}</td></tr>" for s in skills])
                    st.markdown(f'<table class="custom-table">{skills_html}</table>', unsafe_allow_html=True)

                with c2:
                    st.markdown('<div class="section-header">Top Domain Expertise</div>', unsafe_allow_html=True)
                    domains = data.get('domain_expertise', [])[:5] 
                    domains_html = "".join([f"<tr><td>{d}</td></tr>" for d in domains])
                    st.markdown(f'<table class="custom-table">{domains_html}</table>', unsafe_allow_html=True)

                with c3:
                    st.markdown('<div class="section-header">Top Certifications</div>', unsafe_allow_html=True)
                    certs = data.get('certifications', [])[:5] 
                    certs_html = "".join([f"<tr><td>{c}</td></tr>" for c in certs])
                    st.markdown(f'<table class="custom-table">{certs_html}</table>', unsafe_allow_html=True)

                # --- SECTION 3: Key Achievements ---
                st.markdown('<div class="section-header">Key Achievements</div>', unsafe_allow_html=True)
                achievements = data.get('key_achievements', [])[:5] 
                ach_html = "".join([f"<tr><td>{a}</td></tr>" for a in achievements])
                st.markdown(f'<table class="custom-table">{ach_html}</table>', unsafe_allow_html=True)
                                        


            


        
