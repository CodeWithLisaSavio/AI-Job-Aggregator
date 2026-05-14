import chromadb
from google import genai
from google.genai import types

'''
This module defines the JobMatcher class.
It performs Step 1 (Rule-Based Filtering) using ChromaDB's metadata filtering
and
Step 2 (Semantic Ranking) using the candidate's vector.
'''

class JobMatcher:
    def __init__(self, client_ai):
        self.client_ai = client_ai
        # Initialize Persistent Client (saves to chroma_db/ folder)
        self.chroma_client = chromadb.PersistentClient(path="./chroma_db")
        # Access the collection created in database.py
        self.collection = self.chroma_client.get_collection(name="job_listings")
    '''
    def find_best_matches(self, candidate_json, candidate_vector, n_results=10):
        """
        Step 1: Rule-Based Filtering (Metadata)
        Step 2: Semantic Ranking (Vector Similarity)
        """
        
        # --- Step 1: Define Rule-Based Filtering (Metadata) ---
        # 1. Experience Check: Candidate exp >= Job min_exp
        cand_exp = candidate_json.get('total_years_exp', 0)
        
        # 2. Location Logic: Match candidate city OR Remote OR Hybrid
        cand_loc = candidate_json.get('contact_info', {}).get('current_location', "")
        # Simplistic extraction of city name from "City, State" string
        cand_city = cand_loc.split(',')[0].strip() if cand_loc else "Unknown"

        filter_criteria = {
            "$and": [
                
                # The Job's minimum requirement must be LESS THAN OR EQUAL TO the Candidate's actual experience.
                # (This ensures the candidate is qualified for the role)
                {"min_exp": {"$lte": cand_exp}},
                # Requirement: Match city OR Remote OR Hybrid
                {"$or": [
                    {"city": {"$eq": cand_city}},
                    {"city": {"$eq": "Remote"}},
                    {"city": {"$eq": "Hybrid"}}
                ]}
            ]
        }

        # --- Step 2 & 3: Execute Hybrid Search and Semantic Ranking ---
        results = self.collection.query(
            query_embeddings=[candidate_vector],
            where=filter_criteria,
            n_results=n_results,
            include=["documents", "metadatas", "distances"]
        )
        
        return results
    '''

    def find_best_matches(self, candidate_json, candidate_vector, n_results=10):
            # 1. Extract values for filtering
            cand_exp = candidate_json.get('total_years_exp', 0)
            
            # Clean the city name (e.g., "Bengaluru, Karnataka" -> "Bengaluru")
            raw_loc = candidate_json.get('contact_info', {}).get('current_location', "")
            cand_city = raw_loc.split(',')[0].strip()

            print(f"DEBUG: Filtering for City: '{cand_city}' and Max Job Exp: {cand_exp}")

            # 2. Build the Filter
            # We want jobs where:
            # (Job Min Exp <= Candidate Exp) AND (City is Candidate's City OR Remote OR Hybrid)
            filter_criteria = {
                "$and": [
                    {"min_exp": {"$lte": cand_exp}},
                    {"$or": [
                        {"city": {"$eq": cand_city}},
                        {"city": {"$eq": "Remote"}},
                        {"city": {"$eq": "Hybrid"}},
                        {"city": {"$eq": "Anywhere"}} # Added extra flexibility
                    ]}
                ]
            }

            # 3. Execute
            results = self.collection.query(
                query_embeddings=[candidate_vector],
                where=filter_criteria,
                n_results=n_results,
                include=["documents", "metadatas", "distances"]
            )
            
            # 4. Emergency Fallback: If 0 results, try searching without location filter
            if not results['ids'][0]:
                print("DEBUG: No matches found with Location filter. Retrying with Experience only...")
                results = self.collection.query(
                    query_embeddings=[candidate_vector],
                    where={"min_exp": {"$lte": cand_exp}},
                    n_results=n_results,
                    include=["documents", "metadatas", "distances"]
                )

            return results    
