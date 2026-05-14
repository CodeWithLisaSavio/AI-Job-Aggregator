import os
import json
from google import genai
from google.genai import types
import chromadb
from chromadb.config import Settings


#This file handles the connection to ChromaDB and the logic to convert your JSON into vectors.

class JobDatabase:
    def __init__(self, client_ai):
        self.client_ai = client_ai
        # Initialize Persistent Client (saves to chroma_db/ folder)
        self.chroma_client = chromadb.PersistentClient(path="./chroma_db")
        
        # Create or get the collection
        # We use l2 (Squared L2) or cosine similarity
        self.collection = self.chroma_client.get_or_create_collection(
            name="job_listings",
            metadata={"hnsw:space": "cosine"} 
        )

    def generate_embedding(self, text):
        """Generates 256-dim embedding using the verified model."""
        try:
            res = self.client_ai.models.embed_content(
                model='models/gemini-embedding-001',
                contents=text,
                config=types.EmbedContentConfig(
                    task_type='RETRIEVAL_DOCUMENT',
                    output_dimensionality=256
                )
            )
            return res.embeddings[0].values
        except Exception as e:
            print(f"Error embedding job: {e}")
            return None


    def clear_collection(self):
            """
            Deletes all records from the current collection to allow a fresh reload.
            """
            try:
                # Fetch all IDs currently in the collection
                existing_data = self.collection.get()
                ids_to_delete = existing_data['ids']
                
                if ids_to_delete:
                    print(f"Deleting {len(ids_to_delete)} existing records...")
                    self.collection.delete(ids=ids_to_delete)
                    print("Collection cleared successfully.")
                else:
                    print("Collection is already empty.")
            except Exception as e:
                print(f"Error while clearing collection: {e}")





        

    def load_jobs_from_json(self, file_path):
        """Reads JSON, generates vectors, and saves to ChromaDB."""
        if not os.path.exists(file_path):
            print(f"Error: {file_path} not found.")
            return

        with open(file_path, 'r') as f:
            jobs = json.load(f)

        print(f"Processing {len(jobs)} jobs...")

        documents = []
        metadatas = []
        ids = []
        embeddings = []
        
        '''        
        for job in jobs:
            # 1. Construct the Searchable String (Document)
            doc_text = (
                f"Title: {job.get('title')}. Industry: {job.get('industry')}. "
                f"Skills: {job.get('skills')}. Requirements: {job.get('requirements')}. "
                f"Responsibilities: {job.get('responsibilities_text')}"
            )
            
            # 2. Generate the Vector
            vector = self.generate_embedding(doc_text)
            
            if vector:
                # 3. Prepare Metadata
                meta = {
                    "portal": job.get("portal", "Unknown"),
                    "city": job.get("city", "Unknown"),
                    "min_exp": int(job.get("min_experience_years", 0)),
                    "salary_min": float(job.get("min", 0)),
                    "salary_max": float(job.get("max", 0)),
                    "date_posted": str(job.get("date_posted", ""))
                }

                documents.append(doc_text)
                metadatas.append(meta)
                ids.append(str(job.get("job_id")))
                embeddings.append(vector)
        '''
        '''        
        for job in jobs:
            # Navigate the nested JSON structure
            location_info = job.get("location", {})
            requirements_info = job.get("requirements", {})
            compensation_info = job.get("compensation", {})

            # Prepare the searchable text
            doc_text = (
                f"Title: {job.get('title')}. "
                f"Industry: {job.get('industry')}. "
                f"Skills: {', '.join(requirements_info.get('skills', []))}. "
                f"Responsibilities: {job.get('responsibilities_text')}"
            )

            vector = self.generate_embedding(doc_text)

            if vector:
                meta = {
                    "portal": job.get("portal", "Unknown"),
                    "city": location_info.get("city", "Unknown"), # Fix: get from location
                    "min_exp": int(requirements_info.get("min_experience_years", 0)), # Fix: get from requirements
                    "salary_min": float(compensation_info.get("min", 0)),
                    "salary_max": float(compensation_info.get("max", 0)),
                    "date_posted": str(job.get("date_posted", ""))
                }

                documents.append(doc_text)
                metadatas.append(meta)
                ids.append(str(job.get("job_id")))
                embeddings.append(vector)
        '''

        # Inside src/database.py -> load_jobs_from_json loop:

        for job in jobs:
            # --- Correctly Accessing Nested Data ---
            # 1. Get location details from the 'location' dictionary
            location_obj = job.get("location", {})
            city_name = location_obj.get("city", "Unknown")

            # 2. Get requirements from the 'requirements' dictionary
            req_obj = job.get("requirements", {})
            min_exp = req_obj.get("min_experience_years", 0)
            skills_list = req_obj.get("skills", [])

            # 3. Get compensation from the 'compensation' dictionary
            comp_obj = job.get("compensation", {})
            salary_min = comp_obj.get("min", 0)
            salary_max = comp_obj.get("max", 0)

            # --- Construct the Searchable Text (Document) ---
            doc_text = (
                f"Title: {job.get('title')}. Industry: {job.get('industry')}. "
                f"Skills: {', '.join(skills_list)}. "
                f"Responsibilities: {job.get('responsibilities_text')}"
            )
            
            vector = self.generate_embedding(doc_text)
            
            if vector:
                meta = {
                    "portal": job.get("portal", "Unknown"),
                    "city": city_name,
                    "min_exp": int(min_exp),
                    "salary_min": float(salary_min),
                    "salary_max": float(salary_max),
                    "date_posted": str(job.get("date_posted", ""))
                }

                documents.append(doc_text)
                metadatas.append(meta)
                ids.append(str(job.get("job_id")))
                embeddings.append(vector)


        





                

        # 4. Batch upload to Chroma
        if ids:
            self.collection.add(
                ids=ids,
                embeddings=embeddings,
                metadatas=metadatas,
                documents=documents
            )
            print(f"Successfully loaded {len(ids)} jobs into ChromaDB.")

    def query_jobs(self, candidate_vector, n_results=5):
        """Finds top matches based on candidate embedding."""
        return self.collection.query(
            query_embeddings=[candidate_vector],
            n_results=n_results
        )
