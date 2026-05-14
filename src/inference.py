import streamlit as st
import base64
import os
import json
import portalocker
import webbrowser

def app():
    
    # Function to load local image and convert to base64
    def get_base64_of_image(image_file):
        with open(image_file, "rb") as f:
            data = f.read()
        return base64.b64encode(data).decode()

    # Convert local logo.png to base64
    #logo_base64 = get_base64_of_image("JobAggregatorLogo.png")

    # Convert local JobAggregatorLogo.png from data/image folder to base64
    logo_path = os.path.join("data", "image", "JobAggregatorLogo.png")
    logo_base64 = get_base64_of_image(logo_path)
    
    # Header with local logo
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


    st.write('Career Advisor')

    # --- Combined CSS for Blue Theme ---
    st.markdown("""
        <style>
        /* Narrative Box */
        .narrative-box {
            padding: 20px;
            border-radius: 12px;
            border: 1px solid #ffffff33;
            line-height: 1.7;
            margin-top: 10px;
            background-color: #0066cc;
            color: white;
        }

        /* Section Headers */
        .section-header {
            background-color: #003366;
            color: white;
            padding: 8px 12px;
            font-weight: bold;
            border: 1px solid #ffffff33;
            margin-top: 15px;
            border-radius: 6px;
        }

        /* Radio Button Styling */
        div[data-testid="stRadio"] label {
            background-color: #0066cc;
            color: white !important;
            padding: 6px 12px;
            border-radius: 6px;
            margin: 2px;
            border: 1px solid #ffffff33;
            font-size: 16px !important;
            font-weight: bold !important;
            cursor: pointer;
        }
        div[data-testid="stRadio"] label:hover {
            background-color: #0078D4;
            color: #ffffff !important;
        }
        div[data-testid="stRadio"] label p {
            margin: 0px;
        }

        /* Custom Table */
        .custom-table {
            width: 100%;
            border-collapse: collapse;
            color: white;
            margin-bottom: 10px;
            border-radius: 6px;
            overflow: hidden;
        }
        .custom-table th, .custom-table td {
            background-color: #0066cc; 
            padding: 6px 12px;
            border: 1px solid #ffffff33;
            font-size: 16px;
            height: 30px;
            text-align: center;
            vertical-align: middle;
        }
        .custom-table th {
            background-color: #003366 !important; 
            font-weight: bold;
        }
        </style>
        """, unsafe_allow_html=True)

    def load_local_json():
        json_path = os.path.join("data", "json", "narrative.json")
        if not os.path.exists(json_path):
            return None
        try:
            with open(json_path, "r") as f:
                portalocker.lock(f, portalocker.LOCK_SH)
                return json.load(f)
        except:
            return None
    
    data = load_local_json()
    if data:
        if isinstance(data, dict):
            data = [data]
            
        st.title("AI Match Analysis")
        
        job_options = [f"Rank {j.get('rank', 'N/A')}: {j.get('job_title', 'Unknown')}" for j in data]
        
        # Styled radio buttons
        selected_job_label = st.radio("Select Match to Analyze:", job_options, horizontal=True)
        
        idx = job_options.index(selected_job_label)
        job = data[idx]

        # --- Candidate Comparison in Horizontal Blue Grid Style ---
        st.markdown(f"""
        <div class="section-header">Comparing Candidate Profile</div>
        <table class="custom-table">
            <tr>
                <th>Job ID</th>
                <th>Match Score</th>
                <th>Job Rank</th>
                <th>Target Title</th>
            </tr>
            <tr>
                <td>{job.get('job_id', 'Unknown ID')}</td>
                <td>{job.get('match_percentage', '0%')}</td>
                <td>#{job.get('rank', 'N/A')}</td>
                <td>{job.get('job_title', 'N/A')}</td>
            </tr>
        </table>
        """, unsafe_allow_html=True)

        st.divider()

        # --- Blue Themed Narrative Section ---
        st.markdown('<div class="section-header">Match Narrative & Strategic Guidance</div>', unsafe_allow_html=True)
        narrative_text = job.get('ai_narrative', "No narrative available.")
        st.markdown(f'<div class="narrative-box">{narrative_text}</div>', unsafe_allow_html=True)

        st.divider()

        # --- Apply Button ---
        apply_url = "https://www.naukri.com/job-listings-jr-analytics-consultant-turnb-business-services-pvt-ltd-kochi-1-to-4-years-090326502354?src=jobsearchDesk&sid=17782849327641823&xp=3&px=1"
        if st.button("Apply"):
            webbrowser.open_new_tab(apply_url)
    
