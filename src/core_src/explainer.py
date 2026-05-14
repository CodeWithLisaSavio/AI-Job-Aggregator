import os
from google import genai
from google.genai import types

'''
To implement the Explanation Layer
This layer acts as the "Career Advisor" of your project,
turning the technical match data into a persuasive narrative.
'''

class JobExplainer:
    def __init__(self, client_ai):
        """
        Initializes the Explainer with the standardized Gemini 3 Flash client.
        """
        self.client_ai = client_ai
        # Standardizing the model ID for the entire project
        self.model_id = 'gemini-3-flash-preview'

    def generate_explanations(self, candidate_json, top_jobs_list):
        """
        Uses Gemini 3 Flash to generate human-readable career advice.
        """
        explanations = []

        for job in top_jobs_list:
            # Constructing a high-context prompt for Gemini 3
            prompt = f"""
            System Action: Act as a Senior Talent Strategist. 
            Compare the Candidate Profile against the Job Description to provide a 'Match Narrative'.

            CANDIDATE DATA:
            - Current Role: {candidate_json.get('current_role')}
            - Experience: {candidate_json.get('total_years_exp')} Years
            - Top Skills: {candidate_json.get('top_skills')}
            
            JOB DATA:
            - Title: {job['job_title']}
            - Industry: {job['industry']}
            - Requirements: {job['skills']}
            - Salary: {job['salary_min']} to {job['salary_max']}
            
            OUTPUT FORMAT (Markdown):
            1. **The Hook**: How does the salary and location (City: {job['city']}) fit the candidate?
            2. **Skill Gap Analysis**: Identify 1 missing skill and suggest a specific learning path.
            3. **Market Intelligence**: Provide one insight on why this {job['industry']} role is a strong career move in 2026.
            """

            try:
                # Using Gemini 3 Flash Preview
                response = self.client_ai.models.generate_content(
                    model=self.model_id,
                    contents=prompt
                )
                explanations.append(response.text)
            except Exception as e:
                explanations.append(f"⚠️ Reasoning Engine Error: {str(e)}")

        return explanations
