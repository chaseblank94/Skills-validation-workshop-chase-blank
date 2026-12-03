"""Authentication helper for Google Cloud, Vertex AI, and BigQuery."""
import subprocess
import google.auth
import google.oauth2.credentials

def get_credentials():
    """Retrieve Google Cloud credentials.
    
    Attempts standard Application Default Credentials (ADC) first,
    then falls back to gcloud CLI access token if ADC is unavailable.
    Returns None if neither succeeds, allowing downstream SDKs to handle default auth.
    """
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
