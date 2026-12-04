"""Authentication helper for Google Cloud, Vertex AI, and BigQuery using .env credentials."""
import os
import subprocess
from pathlib import Path
from dotenv import load_dotenv

# Ensure .env is loaded
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

import google.auth
import google.oauth2.credentials

def get_credentials():
    """Retrieve Google Cloud credentials from .env or system environment.
    
    1. Checks if GCP_REFRESH_TOKEN, GCP_CLIENT_ID, GCP_CLIENT_SECRET exist in .env.
       If so, constructs UserCredentials directly without needing external files.
    2. Falls back to standard ADC (google.auth.default).
    3. Falls back to gcloud access token if available.
    """
    refresh_token = os.environ.get("GCP_REFRESH_TOKEN")
    client_id = os.environ.get("GCP_CLIENT_ID")
    client_secret = os.environ.get("GCP_CLIENT_SECRET")

    if refresh_token and client_id and client_secret:
        return google.oauth2.credentials.Credentials(
            None,
            refresh_token=refresh_token,
            token_uri="https://oauth2.googleapis.com/token",
            client_id=client_id,
            client_secret=client_secret,
            scopes=["https://www.googleapis.com/auth/cloud-platform"],
        )

    try:
        creds, _ = google.auth.default()
        return creds
    except Exception:
        pass

    try:
        token = subprocess.run(
            ["gcloud", "auth", "print-access-token"],
            capture_output=True,
            text=True,
            check=True
        ).stdout.strip()
        if token:
            return google.oauth2.credentials.Credentials(token)
    except Exception:
        pass

    return None
