import streamlit as st
import base64
import os
import time
import json
import pandas as pd

def safe_load_json(path, retries=3, delay=0.5):
    """Safely load JSON file with retries if it's being written."""
    for attempt in range(retries):
        if os.path.exists(path) and os.path.getsize(path) > 0:
            try:
                with open(path, "r") as f:
                    return json.load(f)
            except json.JSONDecodeError:
                # File might be mid‑write, wait and retry
                time.sleep(delay)
        else:
            time.sleep(delay)
    return []  # fallback empty list

def app():
    # --- Function to load local image and convert to base64 ---
    def get_base64_of_image(image_file):
        with open(image_file, "rb") as f:
            data = f.read()
        return base64.b64encode(data).decode()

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

    st.write("Top 10 Matches")

    # --- Step 1: Load JSON (previous run) ---
    json_path = os.path.join("data", "json", "matched_profile.json")
    matched_profile = safe_load_json(json_path)
    df = pd.DataFrame(matched_profile)

    if df.empty:
        st.warning("No matched_profile.json found or file invalid. Run main.py to generate matches.")

    # --- Step 2: Define column mapping ---
    column_mapping = {
        "job_id": "Job Id",
        "rank": "Rank",
        "job_title": "Job Title",
        "portal": "Portal",
        "city": "Location",
        "min_exp": "Exp Req",
        "match_percentage": "Match %",
        "date_posted": "Date Posted"
    }

    # --- Step 3: Display Table with placeholder ---
    display_cols = list(column_mapping.keys())
    table_placeholder = st.empty()

    if not df.empty:
        df_display = df[display_cols].rename(columns=column_mapping)
        table_placeholder.dataframe(df_display)

    # --- Step 4: Refresh from matched_df ---
    if st.button("🔄 Refresh Matches", key="refresh_button"):
        matched_profile = safe_load_json(json_path)
        df = pd.DataFrame(matched_profile)
        if not df.empty:
            st.success("Dashboard refreshed with latest matches!")
            df_display = df[display_cols].rename(columns=column_mapping)
            table_placeholder.dataframe(df_display)
        else:
            st.error("No updated matches found or file invalid. Please run main.py again.")
