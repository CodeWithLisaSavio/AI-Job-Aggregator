import streamlit as st
from streamlit_option_menu import option_menu
from src import dashboard, upload_resume, job_matches, ten_matches, inference, user_management

# setup page title
st.set_page_config(page_title="AI Job Aggregator", layout="wide")

def sidebar_main_app():
    # ✅ Reset CSS inside the app so login styles are cleared
    st.markdown(
        """
        <style>
        .stApp {
            background: none !important;
            color: inherit !important;
        }
        .block-container {
            padding-top: 2rem !important;
            padding-bottom: 2rem !important;
            max-width: 100% !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    # To set up multi page app
    class MultiApp:
        def __init__(self):
            self.apps = []

        def add_app(self, title, func):
            self.apps.append({
                "title": title,
                "function": func
            })

        def run(self):
            with st.sidebar:        
                app = option_menu(
                    menu_title='Navigation',
                    options=['About','Upload Resume','Profile Match','Top 10 Matches','Inference','Access Control'],
                    icons=['clipboard-data','upload','person-vcard','bullseye','collection-fill','person-fill-lock'],
                    menu_icon='ui-checks-grid',
                    default_index=0,
                    styles={
                        "container": {"padding": "5!important","background-color":'black'},
                        "icon": {"color": "white", "font-size": "20px"}, 
                        "nav-link": {"color":"white","font-size": "20px", "text-align": "left", "margin":"0px", "--hover-color": "#00467A"},
                        "nav-link-selected": {"font-size": "18px","background-color": "#0078D4"},
                    }
                )

                st.sidebar.write("---")
                if st.sidebar.button("Logout"):
                    st.session_state['logged_in'] = False
                    st.rerun()

            if app == "About":
                dashboard.app()
            elif app == "Upload Resume":
                upload_resume.app()    
            elif app == "Profile Match":
                job_matches.app()
            elif app == "Top 10 Matches":
                ten_matches.app()
            elif app == "Inference":
                inference.app()   
            elif app == 'Access Control':
                user_management.app()

    # Run the sidebar navigation
    MultiApp().run()
