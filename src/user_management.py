import streamlit as st
import base64
import os
import pandas as pd
import portalocker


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


    st.write('User Management')


    USER_DB_PATH = os.path.join("data", "user-management", "user_env.csv")
    DEFAULT_USERS = ["admin", "analyst"]

    DEFAULT_DATA = [
        {"username": "admin", "password": "123prompt", "email": "", "first_name": "", "last_name": "", "company": ""},
        {"username": "analyst", "password": "Job_analyst", "email": "", "first_name": "", "last_name": "", "company": ""}
    ]

    # --- Initialize user database ---
    def initialize_user_db():
        os.makedirs(os.path.dirname(USER_DB_PATH), exist_ok=True)
        if not os.path.exists(USER_DB_PATH):
            df = pd.DataFrame(DEFAULT_DATA)
            with portalocker.Lock(USER_DB_PATH, "w", timeout=5) as f:
                df.to_csv(f, index=False)

    def load_users():
        try:
            with portalocker.Lock(USER_DB_PATH, "r", timeout=5) as f:
                df = pd.read_csv(f)
            df = df.fillna("NA")
            return df
        except Exception as e:
            st.error(f"Error loading users: {e}")
            return pd.DataFrame(DEFAULT_DATA)

    def save_users(df):
        try:
            with portalocker.Lock(USER_DB_PATH, "w", timeout=5) as f:
                df.to_csv(f, index=False)
        except Exception as e:
            st.error(f"Error saving users: {e}")

    def edit_user(username, password, email, first_name, last_name, company):
        if username in DEFAULT_USERS:
            return False, "Cannot edit default users."
        df = load_users()
        if username not in df["username"].values:
            return False, "User not found."
        df.loc[df["username"] == username, ["password", "email", "first_name", "last_name", "company"]] = [
            password, email, first_name, last_name, company
        ]
        save_users(df)
        return True, "User details updated successfully."

    def validate_admin(admin_user, admin_pass):
        df = load_users()
        user = df[(df["username"] == admin_user) & (df["password"] == admin_pass)]
        return not user.empty and admin_user == "admin"

    def delete_user(username, admin_user, admin_pass):
        if username in DEFAULT_USERS:
            return False, "Cannot delete default users."
        if not validate_admin(admin_user, admin_pass):
            return False, "Admin credentials invalid."
        df = load_users()
        if username not in df["username"].values:
            return False, "User not found."
        df = df[df["username"] != username]
        save_users(df)
        return True, "User deleted successfully."

    # --- Styling ---
    st.markdown("""
        <style>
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
            text-align: center;
            vertical-align: middle;
        }
        .custom-table th {
            background-color: #003366 !important; 
            font-weight: bold;
        }
        </style>
    """, unsafe_allow_html=True)

    # --- Main App ---
    initialize_user_db()
    st.title("User Management Module")

    # ✅ Tabbed layout instead of radio buttons
    tab1, tab2, tab3 = st.tabs(["View Users", "Edit User", "Delete User"])

    with tab1:
        st.subheader("User Table")
        df = load_users()
        df_display = df.copy()
        # Mask passwords
        df_display["password"] = df_display["password"].apply(lambda x: "********" if x != "NA" else "NA")

        # Add padlock icon for default users
        df_display["username"] = df_display["username"].apply(
        lambda x: f"{x} 🔒" if x in DEFAULT_USERS else x)
    
        st.markdown('<table class="custom-table"><tr>' +
                    ''.join([f"<th>{col}</th>" for col in df_display.columns]) +
                    "</tr>" +
                    ''.join([f"<tr>{''.join([f'<td>{val}</td>' for val in row])}</tr>" for row in df_display.values]) +
                    "</table>", unsafe_allow_html=True)

    with tab2:
        st.subheader("Edit User Details")
        st.info("Default accounts (admin, analyst) are protected and cannot be edited.")
        

        df = load_users()
        non_default_users = [u for u in df["username"].values if u not in DEFAULT_USERS]
        if non_default_users:
            selected_user = st.selectbox("Select User", non_default_users)
            user_row = df[df["username"] == selected_user].iloc[0]

            # Pre-fill fields
            password = st.text_input("Password", value=user_row["password"], type="password")
            email = st.text_input("Email", value=user_row["email"] if user_row["email"] != "NA" else "")
            first_name = st.text_input("First Name", value=user_row["first_name"] if user_row["first_name"] != "NA" else "")
            last_name = st.text_input("Last Name", value=user_row["last_name"] if user_row["last_name"] != "NA" else "")
            company = st.text_input("Company", value=user_row["company"] if user_row["company"] != "NA" else "")

            if st.button("Update"):
                success, msg = edit_user(selected_user, password, email, first_name, last_name, company)
                if success:
                    st.success(msg)
                else:
                    st.error(msg)
        else:
            st.info("No non-default users available to edit.")

    with tab3:
        st.subheader("Delete User")
        st.info("Default accounts (admin, analyst) are protected and cannot be deleted.")
        df = load_users()
        non_default_users = [u for u in df["username"].values if u not in DEFAULT_USERS]
        if non_default_users:
            selected_user = st.selectbox("Select User to Delete", non_default_users)
            admin_user = st.text_input("Admin Username")
            admin_pass = st.text_input("Admin Password", type="password")
            if st.button("Delete"):
                success, msg = delete_user(selected_user, admin_user, admin_pass)
                if success:
                    st.success(msg)
                else:
                    st.error(msg)
        else:
            st.info("No non-default users available to delete.")






    
