import streamlit as st
import pandas as pd
from google.cloud import bigquery
from google.oauth2 import service_account

# --- BIGQUERY SETUP ---

def get_gcp_credentials():
    """Gets GCP credentials from Streamlit secrets."""
    creds_json = {
        "type": st.secrets["gcp_service_account"]["type"],
        "project_id": st.secrets["gcp_service_account"]["project_id"],
        "private_key_id": st.secrets["gcp_service_account"]["private_key_id"],
        "private_key": st.secrets["gcp_service_account"]["private_key"].replace('\n', '\n'),
        "client_email": st.secrets["gcp_service_account"]["client_email"],
        "client_id": st.secrets["gcp_service_account"]["client_id"],
        "auth_uri": st.secrets["gcp_service_account"]["auth_uri"],
        "token_uri": st.secrets["gcp_service_account"]["token_uri"],
        "auth_provider_x509_cert_url": st.secrets["gcp_service_account"]["auth_provider_x509_cert_url"],
        "client_x509_cert_url": st.secrets["gcp_service_account"]["client_x509_cert_url"]
    }
    credentials = service_account.Credentials.from_service_account_info(creds_json)
    return credentials

@st.cache_data(ttl=300)
def read_data():
    """Reads all data from the BigQuery table."""
    try:
        credentials = get_gcp_credentials()
        client = bigquery.Client(credentials=credentials, project=credentials.project_id)
        table_id = st.secrets["bigquery"]["table_id"]
        query = f"SELECT * FROM `{table_id}` ORDER BY match_date DESC, game_number ASC"
        df = client.query(query).to_dataframe()
        return df
    except Exception as e:
        st.error(f"Error connecting to BigQuery: {e}")
        return pd.DataFrame()

def write_data(df_to_write):
    """Writes a DataFrame to the BigQuery table."""
    try:
        credentials = get_gcp_credentials()
        client = bigquery.Client(credentials=credentials, project=credentials.project_id)
        table_id = st.secrets["bigquery"]["table_id"]
        
        job_config = bigquery.LoadJobConfig(
            # All columns are strings, except for scores and game number
            schema=[
                bigquery.SchemaField("match_id", "STRING"),
                bigquery.SchemaField("game_number", "INTEGER"),
                bigquery.SchemaField("game_type", "STRING"),
                bigquery.SchemaField("player1", "STRING"),
                bigquery.SchemaField("player2", "STRING"),
                bigquery.SchemaField("p1_score", "INTEGER"),
                bigquery.SchemaField("p2_score", "INTEGER"),
                bigquery.SchemaField("match_date", "DATE"),
                bigquery.SchemaField("game_winner", "STRING"),
            ],
            write_disposition="WRITE_APPEND",
        )

        job = client.load_table_from_dataframe(df_to_write, table_id, job_config=job_config)
        job.result()  # Wait for the job to complete
        
        st.success("Match successfully recorded!")
        # Clear the cache to force a re-read of the data
        st.cache_data.clear()
        return True
    except Exception as e:
        st.error(f"Error writing to BigQuery: {e}")
        return False
