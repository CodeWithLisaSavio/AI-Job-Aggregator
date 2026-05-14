import streamlit as st
import base64
import os
from dotenv import load_dotenv
from google import genai
import pandas as pd
import json
from src.core_src.database import JobDatabase # Handles the connection to ChromaDB and the logic to convert your JSON into vectors.
from src.core_src.matcher import JobMatcher # From the matcher.py to call the JobMatcher after extracting the candidate's data.
from src.core_src.explainer import JobExplainer # To call function in Explanation Layer (src/core_src/explainer.py)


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


    st.write('Job Matches')


    # Access candidate data if available
    if "candidate_json_data" in st.session_state and "candidate_vector" in st.session_state:
        st.write("Candidate Profile (JSON):")
        #st.json(st.session_state["candidate_json_data"])

        st.write("Candidate Embedding Vector:")
        #st.write(st.session_state["candidate_vector"])
    else:
        st.warning("No candidate profile data available. Please upload a resume and generate embedding first.")



    ####################################################################
    '''
    To Load job_basket.json data into ChromaDB
    
    To effectively store bulk job records in ChromaDB,
    Vector (Embedding)— which allows for semantic searching
    and
    Metadata which allows for hard filtering (e.g., "only jobs in Bengaluru" or "only Full-time")
    '''
    ####################################################################

    # Step 1: Load environment variables
    load_dotenv()

    # Step 2: Configure Gemini API client
    client = genai.Client()

    # Step 3: Initialize Database helper
    db = JobDatabase(client)

    # Step 4: Load the 1,000 jobs (only needs to be done once)
    # Check if collection is empty before loading to save API costs



    '''
    if db.collection.count() == 0:
        print("Database empty. Loading jobs from data/json/job_basket.json...")
        db.load_jobs_from_json("data/json/job_basket.json")
    else:
        print(f"Database already contains {db.collection.count()} jobs.")

    print("\n--- System Ready for Candidate Matching ---")
    '''

    # 2. Check number of records in chromaDB collection
    
    record_count = db.collection.count()

    if record_count == 0:
        print("Database is currently empty.")
        #print("Loading initial jobs from data/job_basket.json...")

        st.write("Database is currently empty.")
        st.write("Loading initial jobs from data/json/job_basket.json...")
        
        db.load_jobs_from_json("data/json/job_basket.json")
    else:
        # 3. If not empty, show count and ask user
        print(f"\nDatabase currently contains: {record_count} records.")
        st.write(f"\nDatabase currently contains: {record_count} records.")
        
        #reload_record_flag = input("Reload record to collection [Y / N]: ").strip().upper()
        
        # Create two columns for horizontal alignment
        col1, col2 = st.columns([1,3])  # ratio: input wider, button narrower

        with col1:
            reload_record_flag = st.radio(
                "Reload record to collection?",
                options=["Yes - Reload", "No - Don't load Again"],
                index=1,  # default to "N"
                horizontal=True,  # show options side by side
                key="reload_flag"
            )

        with col2:
            st.write("")
            st.write("")
            st.write("")
            submit_clicked = st.button("Submit", key="submit_reload")

        # Handle submit action
        if submit_clicked:
            st.write(f"Reload record flag selected: {reload_record_flag}")
            # You can now use reload_record_flag in your logic
            if reload_record_flag == "Y":
                st.success("Clearing database for a fresh reload...")
                db.clear_collection()
                st.success("Record will be reloaded into collection.")
                db.load_jobs_from_json("data/json/job_basket.json")
                st.write(f"\nDatabase currently contains: {record_count} records.")
            else:
                st.info("Skipping reload. Using existing records in ChromaDB.")
            st.write("System Ready for Candidate Matching")

        # --- Matching Engine Execution ---

        execute_profile_matching_clicked = st.button("Execute Profile Matching", key="matched_button")

        if execute_profile_matching_clicked:
            st.write("Started Matching Candidate Profile with Job Basket...")
            
            '''
            # Save into session_state so other pages can access
            st.session_state["candidate_json_data"] = candidate_json_data
            st.session_state["candidate_vector"] = candidate_vector            
            '''

            
            matcher = JobMatcher(client)
            matches = matcher.find_best_matches(st.session_state["candidate_json_data"], st.session_state["candidate_vector"])

            print("\n --- Printing Matches----")
            print(matches)
            print("\n --- Completed Printing Matches----")
            st.write("Completed Matching Candidate Profile with Job Basket")

            

            # --- Generate JSON and Display Match Results ---
            # --- Display Results ---

            # Prepare a list to store data for the DataFrame and JSON
            matched_results_list = []


            for i in range(len(matches['ids'][0])):
                # Extract basic info
                job_id = matches['ids'][0][i]
                metadata = matches['metadatas'][0][i]
                distance = matches['distances'][0][i]
                doc_str = matches['documents'][0][i]

                
                # Calculate Match %
                match_percentage = max(0, round((1 - distance) * 100, 2))
                
                # Parse job title and other details from the document string
                # Assuming format: "Title: [Title]. Industry: [Ind]. Skills: [Sks]. Responsibilities: [Resp]"
                parts = doc_str.split(". ")
                job_title = parts[0].replace("Title: ", "").strip()
                industry = parts[1].replace("Industry: ", "").strip() if len(parts) > 1 else "N/A"
                skills = parts[2].replace("Skills: ", "").strip() if len(parts) > 2 else "N/A"
                responsibilities = parts[3].replace("Responsibilities: ", "").strip() if len(parts) > 3 else "N/A"

                # Create a detailed dictionary for this match
                match_entry = {
                    "job_id": job_id,
                    "rank": i + 1,
                    "job_title": job_title,
                    "portal": metadata.get('portal', 'N/A'),
                    "city": metadata.get('city', 'N/A'),
                    "min_exp": metadata.get('min_exp', 0),
                    "match_percentage": f"{match_percentage}%",
                    "industry": industry,
                    "skills": skills,
                    "responsibilities": responsibilities,
                    "salary_min": metadata.get('salary_min', 0),
                    "salary_max": metadata.get('salary_max', 0),
                    "date_posted": metadata.get('date_posted', 'N/A')
                }
                
                matched_results_list.append(match_entry)

                # Print the table row
                row = (f"| {i+1:<4} | {job_title[:30]:<30} | {metadata.get('portal', 'N/A'):<15} | "
                       f"{metadata.get('city', 'N/A'):<15} | {metadata.get('min_exp', 0):<8} | {match_percentage:<8}% |")
                print(row)

            # --- Step 5: Create DataFrame (matched_df) ---
            matched_df = pd.DataFrame(matched_results_list)
            
            # Sort by Match Percentage (highest first) just in case
            # matched_df = matched_df.sort_values(by="rank") 

            print("\n--- Dataframe 'matched_df' Created ---")
            print(matched_df[['job_id', 'rank', 'match_percentage']].head()) # Show preview

            # --- Step 6: Save to JSON in data/ folder ---
            output_path = os.path.join("data","json", "matched_profile.json")
            
            # Ensure data directory exists
            os.makedirs("json", exist_ok=True)
            
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(matched_results_list, f, indent=4)
                    
            print(f"\n✅ Success! Matched profiles stored in: {output_path}")
            #st.write(f"\n✅ Success! Matched profiles stored in: {output_path}")
            st.write(f"\n✅ Success! Matched profiles Created. Check in Top 10 Tab ...")



            '''
            Explanation Layer (src/explainer.py)
            To call function in Explanation Layer (src/explainer.py)
            This layer acts as the "Career Advisor" of your project,
            turning the technical match data into a persuasive narrative.
            '''
            # --- Step 7: The Explanation Layer (Gemini 3) ---
            print("\n--- Consulting Gemini 3 Flash for Career Insights ---")
            explainer = JobExplainer(client)

            # Select top 5 matches for deep analysis
            top_5_matches = matched_results_list[:5]
            #ai_reasoning = explainer.generate_explanations(candidate_json_data, top_5_matches)
            ai_reasoning = explainer.generate_explanations(st.session_state["candidate_json_data"], top_5_matches)
            

            # Display the Narrative
            print("\n" + "="*80)
            print("📌 AI STRATEGIC MATCH REASONING")
            print("="*80)

        # --- Step 8: Save Narratives to JSON ---
            narrative_results = []
            
            # Pair the match info with its corresponding AI narrative
            for idx, narrative in enumerate(ai_reasoning):
                job = top_5_matches[idx]
                narrative_entry = {
                    "rank": job['rank'],
                    "job_id": job['job_id'],
                    "job_title": job['job_title'],
                    "match_percentage": job['match_percentage'],
                    "ai_narrative": narrative
                }
                narrative_results.append(narrative_entry)

            narrative_output_path = os.path.join("data","json", "narrative.json")
            
            with open(narrative_output_path, "w", encoding="utf-8") as f:
                json.dump(narrative_results, f, indent=4)
                    
            print(f"\n✅ Narrative insights stored in: {narrative_output_path}")
            st.write(f"\n✅ Success! Narrative insights created. Check in Inference Tab ...")





            

            for idx, narrative in enumerate(ai_reasoning):
                job = top_5_matches[idx]
                print(f"\nRANK {job['rank']}: {job['job_title']} | {job['match_percentage']} Match")
                print(narrative)
                print("-" * 80)

