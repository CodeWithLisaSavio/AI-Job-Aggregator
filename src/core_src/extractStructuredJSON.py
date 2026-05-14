
import os
from dotenv import load_dotenv
import json
from jsonschema import validate
from google import genai
from google.genai import types

# Initialize Client once
#client = genai.Client(api_key="YOUR_GEMINI_API_KEY")



# Step 1: Load environment variables
load_dotenv()

# Step 2: Configure Gemini API client
client = genai.Client()
#genai.configure(api_key=os.getenv("GEMINI_API_KEY"))



def extract_structured_json_and_embed(extracted_raw_test_from_resume):
    """
    Returns: (structured_json, embedding_vector)
    """

    # Step 3: Load JSON Schema
    #with open("JSONSchemaforCandidateProfile.json", "r") as schema_file:
    #    schema = json.load(schema_file)

    # Build the path to the schema file inside src/
    schema_path = os.path.join(os.path.dirname(__file__), "JSONSchemaforCandidateProfile.json")

    # Open and load the schema
    with open(schema_path, "r", encoding="utf-8") as schema_file:
        schema = json.load(schema_file)
    '''
    Note:
    - __file__ gives the full path of the current script (extractStructuredJSON.py).
    - os.path.dirname(__file__) gives the folder containing that script (your src/ folder).
    - os.path.join(..., "JSONSchemaforCandidateProfile.json") correctly points to the schema file inside src/.
    '''
    
        

    # Step 4: Assign extracted raw test from resume to user prompt 
    prompt_text = extracted_raw_test_from_resume

    

    # Step 5: Define system instruction
    system_instruction = (
        "You are an expert AI Recruitment Specialist and Data Extraction Engine. "
        "Your task is to parse unstructured text from a candidate's resume and transform it into a highly structured JSON format. "
        "Schema Adherence : You must strictly follow the provided JSON Schema (JSONSchemaforCandidateProfile.json) "
        + json.dumps(schema) +
        "\n\nData:\n" + prompt_text +
        "\n\nData Types:Ensure 'total_years_exp' is an integer. Ensure 'top_skills', 'domain_expertise', 'certifications', and 'key_achievements' are lists of strings., "
        "Experience Calculation:Calculate 'total_years_exp' by summing the durations of all professional roles. Round to the nearest whole number."
        "Accuracy:Do not hallucinate. If a specific field (like 'phone' or a specific 'certification') is missing from the text, return null or an empty list []."
        "Contextual Extraction: Extract 'key_achievements' by identifying bullet points that demonstrate impact (e.g., 'reduced manual entry by 40%')."
        "Output: Return ONLY a valid JSON object. Do not include markdown formatting like ```json or any conversational filler."
        "The user will provide a cleaned string of text + prompt_text + extracted from a PDF resume."
    )

    # Step 6: Build config
    config = types.GenerateContentConfig(
        thinking_config=types.ThinkingConfig(thinking_level="low"),
        system_instruction=system_instruction,
        temperature=0.7,
        top_p=0.95,
        max_output_tokens=1500,
        response_mime_type="application/json"
    )


    # Step 7: Call Gemini API
    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=prompt_text,
        config=config
    )

    # Step 8: Capture Gemini output
    output_text = response.text
    print("Raw Gemini Output:\n", output_text)


    # Step 9: Validate against schema and save to file
    try:
        output_json = json.loads(output_text)
        validate(instance=output_json, schema=schema)
        print("\n Output is valid JSON matching the schema.")

        

        # Build path relative to project root
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))   # src/
        #PROJECT_ROOT = os.path.join(BASE_DIR, "..")             # ai_job_finder_WithGUI/
        #json_dir = os.path.join(PROJECT_ROOT, "data", "json")
        json_dir = os.path.join("data", "json")
        print("Root Dir :",BASE_DIR)
        print("final json folder :",json_dir)

        # Ensure folder exists
        os.makedirs(json_dir, exist_ok=True)

        # Full path to save file
        json_path = os.path.join(json_dir, "LLM_candidate_profile_structured_data.json")

        # Save final JSON into file
        with open(json_path, "w") as outfile:
            json.dump(output_json, outfile, indent=4)




        

        # Save final JSON into file
        #with open("LLM_candidate_profile_structured_data.json", "w") as outfile:
            #json.dump(output_json, outfile, indent=4)

        print("\n Final JSON saved as 'LLM_candidate_profile_structured_data.json'")

        structured_data = output_json   # This is assign output json created to structured_data for further processing

    except Exception as e:
        print("\n Schema validation failed:", e)
        
    # To create 256-Dimensional Embedding ###################################
    
    # 1. Prepare the "Searchable Profile String" based on your recommendations
    # We use .get(field, []) to prevent errors if a field is missing
    
    #########################################################################

    print("--- Available Embedding Models ---")
    for m in client.models.list():
        # The error message suggested 'supported_actions'
        if 'embedContent' in m.supported_actions:
            print(f"Model Name: {m.name}")
    print("----------------------------------")

    # Current Role (Contextual Intent)
    role = structured_data.get('current_role', {}).get('title', 'company')

    # Skills + Domain (Semantic Mapping)
    skills = ", ".join(structured_data.get('top_skills', []))
    domain = ", ".join(structured_data.get('domain_expertise', []))

    # Achievements (Proof of Competence)
    achievements = " ".join(structured_data.get('key_achievements', []))

    # Combine into the final semantic "Blob"
    text_to_embed = (
        f"Current Role: {role}. "
        f"Expertise in {domain} with skills in {skills}. "
        f"Significant achievements: {achievements}"
    )

    # 2. Create the 256-dimensional embedding
    embed_res = client.models.embed_content(
        model='models/gemini-embedding-001',  
        contents=text_to_embed,
        config=types.EmbedContentConfig(
            task_type='RETRIEVAL_QUERY',
            output_dimensionality=256
            
        )
    )

    # 3. Extract the final vector
    vector = embed_res.embeddings[0].values



    

    




    
    '''
    # 2. Create a 256-dimensional embedding
    # Combine title and skills for a rich semantic representation
    text_to_embed = f"{structured_data.get('current_role', '')} specialized in {', '.join(structured_data.get('top_5_skills', []))}"
    
    embed_res = client.models.embed_content(
        model='text-embedding-004',
        contents=text_to_embed,
        config=types.EmbedContentConfig(
            task_type='RETRIEVAL_QUERY',
            output_dimensionality=256
        )
    )
    
    vector = embed_res.embeddings[0].values
    '''
    return structured_data, vector  #candidate_json_data, candidate_vector
    #return structured_data
    #return output_json



'''
# Simple way to read the file into a variable
with open("rawTextResumeAS.txt", "r", encoding="utf-8") as f:
    raw_text_resume = f.read()

# Now raw_text_resume holds the entire file content
print(raw_text_resume)


extracted_structured_json_and_embed = extract_structured_json_and_embed(raw_text_resume)
print("=== Structured Json and 256-dimensional embedding ===")
print(extracted_structured_json_and_embed)
'''


