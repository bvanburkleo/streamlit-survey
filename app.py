import streamlit as st
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from datetime import datetime
import pandas as pd

# --------------------
# DATA FOR THE 18 PROFILES
# This data does not need to be changed.
# --------------------

profiles = [
    {"id": 1, "price": "$8.99", "ad_plan": "With ads", "streams": 1, "content": "Primary Original"},
    {"id": 2, "price": "$8.99", "ad_plan": "With ads", "streams": 4, "content": "Primary Original"},
    {"id": 3, "price": "$8.99", "ad_plan": "With ads", "streams": 2, "content": "Large Licensed Catalog"},
    {"id": 4, "price": "$12.99", "ad_plan": "With ads", "streams": 1, "content": "Large Licensed Catalog"},
    {"id": 5, "price": "$12.99", "ad_plan": "With ads", "streams": 4, "content": "Hybrid Model"},
    {"id": 6, "price": "$12.99", "ad_plan": "With ads", "streams": 2, "content": "Large Licensed Catalog"},
    {"id": 7, "price": "$16.99", "ad_plan": "With ads", "streams": 1, "content": "Primary Original"},
    {"id": 8, "price": "$16.99", "ad_plan": "With ads", "streams": 4, "content": "Large Licensed Catalog"},
    {"id": 9, "price": "$16.99", "ad_plan": "With ads", "streams": 2, "content": "Hybrid Model"},
    {"id": 10, "price": "$8.99", "ad_plan": "No ads", "streams": 1, "content": "Large Licensed Catalog"},
    {"id": 11, "price": "$8.99", "ad_plan": "No ads", "streams": 4, "content": "Hybrid Model"},
    {"id": 12, "price": "$8.99", "ad_plan": "No ads", "streams": 2, "content": "Hybrid Model"},
    {"id": 13, "price": "$12.99", "ad_plan": "No ads", "streams": 1, "content": "Hybrid Model"},
    {"id": 14, "price": "$12.99", "ad_plan": "No ads", "streams": 4, "content": "Primary Original"},
    {"id": 15, "price": "$12.99", "ad_plan": "No ads", "streams": 2, "content": "Primary Original"},
    {"id": 16, "price": "$16.99", "ad_plan": "No ads", "streams": 1, "content": "Large Licensed Catalog"},
    {"id": 17, "price": "$16.99", "ad_plan": "No ads", "streams": 4, "content": "Large Licensed Catalog"},
    {"id": 18, "price": "$16.99", "ad_plan": "No ads", "streams": 2, "content": "Primary Original"}
]


# --------------------
# GOOGLE SHEETS CONNECTION
# This logic does not need to be changed.
# --------------------
scope = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive"
]

def get_gspread_client():
    try:
        creds_json = {
            "type": st.secrets["gcp_service_account"]["type"],
            "project_id": st.secrets["gcp_service_account"]["project_id"],
            "private_key_id": st.secrets["gcp_service_account"]["private_key_id"],
            "private_key": st.secrets["gcp_service_account"]["private_key"].replace('\\n', '\n'),
            "client_email": st.secrets["gcp_service_account"]["client_email"],
            "client_id": st.secrets["gcp_service_account"]["client_id"],
            "auth_uri": st.secrets["gcp_service_account"]["auth_uri"],
            "token_uri": st.secrets["gcp_service_account"]["token_uri"],
            "auth_provider_x509_cert_url": st.secrets["gcp_service_account"]["auth_provider_x509_cert_url"],
            "client_x509_cert_url": st.secrets["gcp_service_account"]["client_x509_cert_url"],
        }
        creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_json, scope)
        client = gspread.authorize(creds)
        return client
    except Exception as e:
        st.error(f"Failed to connect to Google Sheets. Please check your credentials. Error: {e}")
        return None

def write_to_sheet(client, data_row):
    try:
        sheet_name = "Streaming Service Survey Responses"
        sheet = client.open(sheet_name).sheet1
        sheet.append_row(data_row)
        return True
    except gspread.exceptions.SpreadsheetNotFound:
        st.error(f"Spreadsheet '{sheet_name}' not found. Please check the name and sharing permissions.")
        return False
    except Exception as e:
        st.error(f"An error occurred while writing to the sheet: {e}")
        return False

# -----------------------------------
# STREAMLIT APP LAYOUT - RESTRUCTURED
# -----------------------------------

st.set_page_config(layout="wide", page_title="Streaming Service Survey")

# --- Form starts here to contain all input elements ---
with st.form(key='survey_form', clear_on_submit=True):

    # 1. "Your Information" section at the top
    st.title("Your Information")
    name = st.text_input("Name (Optional)")
    email = st.text_input("Email (Optional)")
    st.divider()

    # 2. "Survey Overview" section
    st.header("Survey Overview - Streaming Subscription Service")
    st.markdown("""
    We're exploring preferences for streaming subscription services. You'll be shown a series of service offerings that differ on four key features. For each service, please imagine you could sign up for that plan and rate how attractive it is to you on a 1 to 7 scale (1 = least preferable, 7 = most preferable).
    """)
    st.divider()

    # 3. "Service Offering Description" section
    st.header("Service Offering Description")
    with st.expander("**Click here to see Attributes & Levels**", expanded=True):
        st.subheader("Price per Month")
        st.markdown("""
        - **$8/month** - The lowest price point.
        - **$12/month** - A mid-range price.
        - **$16/month** - The highest price point.
        """)

        st.subheader("Advertising Plan")
        st.markdown("""
        - **With ads** - Movies and shows are occasionally interrupted by advertisements.
        - **No ads** - Unlimited viewing with no ads.
        """)

        st.subheader("Screens at Once")
        st.markdown("""
        - **1 screen** - You can watch on only one device at a time.
        - **2 screens** - Two people can stream simultaneously on different devices.
        - **4 screens** - Up to four simultaneous streams on separate devices.
        """)

        st.subheader("Content Library")
        st.markdown("""
        - **Primary Original** - Mostly original content produced by the streaming service.
        - **Large Licensed Catalog** - A wide range of movies and TV shows licensed from other studios.
        - **Hybrid Model** - A balance of original content and licensed titles.
        """)
    st.divider()

    # 4. "How to Rate Each Service" section
    st.header("How to Rate Each Service")
    st.info("For each profile you see, consider all four attributes together and indicate how appealing that specific combination is to you by choosing a number from 1 to 7.")
    st.divider()

    # 5. "Rate Each Profile" section
    st.header("Rate Each Profile")
    
    ratings = {}
    for profile in profiles:
        st.subheader(f"Profile {profile['id']}")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Price", profile["price"])
        col2.metric("Ad Plan", profile["ad_plan"])
        col3.metric("Simultaneous Streams", profile["streams"])
        col4.metric("Content Library", profile["content"])

        ratings[profile['id']] = st.radio(
            "Please rate the attractiveness of this service offering from 1 to 7 (1 = least preferable, 7 = most preferable):",
            options=list(range(1, 8)),
            horizontal=True,
            index=3,
            key=f"rating_{profile['id']}"
        )
        st.divider()

    st.subheader("Final Comments")
    comments = st.text_area("Additional Comments (Optional)")
    
    submitted = st.form_submit_button("Submit All Responses")

    if submitted:
        gspread_client = get_gspread_client()
        if gspread_client:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            all_ratings = [ratings[p['id']] for p in profiles]
            new_row = [timestamp, name, email, comments] + all_ratings

            if write_to_sheet(gspread_client, new_row):
                st.balloons()
                st.success("Thank You! Your responses have been recorded.")

