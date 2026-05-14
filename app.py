import streamlit as st
import pandas as pd
import os
import base64
from src.sidebar_main import sidebar_main_app  # To call sidebar main app function.

# --- CONFIGURATION ---
USER_DB_PATH = "data/user-management/user_env.csv"

# --- PAGE CONFIG ---
st.set_page_config(page_title="AI Job Aggregator", page_icon="🎯", layout="centered")

# --- CUSTOM CSS FOR BACKGROUND & STYLING ---
def add_bg_and_styling():
    # Example Dark Green Background
    st.markdown(
        f"""
        <style>
        .stApp {{
            #background: linear-gradient(135deg, #002b2b 0%, #004d4d 100%);
            background: linear-gradient(90deg, #0078D4, #004578);
            color: white;
        }}
        
        .login-box {{
            #background-color: white;
            background-color: #0078D4;
            padding: 2rem;
            border-radius: 10px;
            color: #333;
            box-shadow: 0px 4px 15px rgba(0,0,0,0.3);
            /* ADD THIS LINE TO INCREASE HEIGHT */
            min-height: 5px;
        }}
        
        </style>
        """,
        unsafe_allow_html=True
    )

# --- USER DATABASE HANDLING ---
def initialize_user_db():
    if not os.path.exists(USER_DB_PATH):
        df = pd.DataFrame([
            {"username": "admin", "password": "123prompt"},
            {"username": "analyst", "password": "Job_analyst"}
        ])
        os.makedirs("data", exist_ok=True)
        df.to_csv(USER_DB_PATH, index=False)

def check_login(username, password):
    df = pd.read_csv(USER_DB_PATH)
    user = df[(df['username'] == username) & (df['password'] == password)]
    return not user.empty

def register_user(username, password):
    df = pd.read_csv(USER_DB_PATH)
    if username in df['username'].values:
        return False
    new_user = pd.DataFrame([{"username": username, "password": password}])
    df = pd.concat([df, new_user], ignore_index=True)
    df.to_csv(USER_DB_PATH, index=False)
    return True

# --- UI LOGIC ---
def main():
    add_bg_and_styling()
    initialize_user_db()

    if 'logged_in' not in st.session_state:
        st.session_state['logged_in'] = False

    if not st.session_state['logged_in']:
        col1, col2 = st.columns([1, 1.5])
        
        with col1:
            # ✅ Changed: load logo from local "image" folder
            st.image("data/image/JobAggregatorLogo.png", width=200)  
            st.title("AI Job Aggregator")
            st.subheader("Smart Job Matching Powered by AI")
    

        with col2:
            st.markdown('<div class="login-box">', unsafe_allow_html=True)
            #st.markdown('<div class="login-title">AI Job Aggregator</div>', unsafe_allow_html=True)  # ✅ Blue header inside box
            st.header("🔒 Login")

            
            tab1, tab2 = st.tabs(["Login", "Register"])
            st.info("""
            **Features:**
            * Smart Resume Text Extraction
            * Structured Candidate Data Parsing
            * Vector Embeddings in ChromaDB
            * Job Storage with Metadata Fields
            * Cosine Similarity Semantic Matching
            * AI‑Driven Match Explanations
            * Flow Orchestration & Data Export
            """)            
            
            with tab1:
                u = st.text_input("Username", key="login_u")
                p = st.text_input("Password", type="password", key="login_p")
                if st.button("Login", use_container_width=True):
                    if check_login(u, p):
                        st.session_state['logged_in'] = True
                        st.session_state['user'] = u
                        st.rerun()
                    else:
                        st.error("Invalid Username or Password")
            
            with tab2:
                new_u = st.text_input("New Username")
                new_p = st.text_input("New Password", type="password")
                if st.button("Register", use_container_width=True):
                    if register_user(new_u, new_p):
                        st.success("Registration successful! Please login.")
                    else:
                        st.error("Username already exists.")

            st.markdown('</div>', unsafe_allow_html=True)

    else:
         sidebar_main_app()
         # Here you will integrate sidebar main logic: PDF Upload, Matching, etc.




if __name__ == "__main__":
    main()
