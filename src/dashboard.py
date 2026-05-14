import streamlit as st
import base64
import os
import json
import pandas as pd
from PIL import Image

# setup page title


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


    st.write('')


    

    # Path to your image file
    image_path = os.path.join("data", "image", "dashboard-image.png")

    # Check if file exists
    if os.path.exists(image_path):
        # Use width instead of use_column_width
        img = Image.open(image_path)
        # Resize to specific width and height
        
        img_resized = img.resize((1250, 575))  # (width, height)

        #st.image(img_resized, caption="", use_container_width=False)

        # Show with new width options
        st.image(img_resized, caption="", width="stretch")  # fills container

        #st.image(image_path, caption="", width=1250)
    else:
        st.error(f"Image not found at: {image_path}")



'''

    # --- Step 1: Load JSON (previous run) ---
    # --- Step 1: Load JSON (previous run) ---
    json_path = os.path.join("data", "json", "matched_profile.json")
    if os.path.exists(json_path):
        with open(json_path, "r") as f:
            matched_profile = json.load(f)
        df = pd.DataFrame(matched_profile)
    else:
        st.warning("No matched_profile.json found. Run main.py to generate matches.")
        df = pd.DataFrame()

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
    display_cols = list(column_mapping.keys())   # keep only required columns
    table_placeholder = st.empty()

    if not df.empty:
        # Apply mapping to rename columns
        df_display = df[display_cols].rename(columns=column_mapping)
        #df_display_styled = df_display.style.set_properties(**{'text-align': 'center'})


        
        table_placeholder.dataframe(df_display, width="stretch")

    # --- Step 4: Refresh from matched_df ---
    if st.button("🔄 Refresh Matches"):
        if os.path.exists(json_path):
            with open(json_path, "r") as f:
                matched_profile = json.load(f)
            df = pd.DataFrame(matched_profile)
            st.success("Dashboard refreshed with latest matches!")
            # overwrite the existing table with renamed columns
            df_display = df[display_cols].rename(columns=column_mapping)
            #df_display_styled = df_display.style.set_properties(**{'text-align': 'center'})


            
            table_placeholder.dataframe(df_display, width="stretch")
        else:
            st.error("No updated matches found. Please run main.py again.")

'''
