import os
import requests
from dotenv import load_dotenv

load_dotenv("challenge-6-dept-of-snow/.env")
refresh_token = os.environ.get("GCP_REFRESH_TOKEN")
client_id = os.environ.get("GCP_CLIENT_ID")
client_secret = os.environ.get("GCP_CLIENT_SECRET")
project_id = os.environ.get("GOOGLE_CLOUD_PROJECT", "qwiklabs-gcp-04-92c1cbe8bfbb")

token_resp = requests.post("https://oauth2.googleapis.com/token", data={
    "grant_type": "refresh_token",
    "refresh_token": refresh_token,
    "client_id": client_id,
    "client_secret": client_secret,
}).json()
access_token = token_resp["access_token"]

headers = {
    "Authorization": f"Bearer {access_token}",
    "X-Goog-User-Project": project_id,
    "Content-Type": "application/json"
}

engine_id = "challenge-6-ads_1796412879469"
engine_name = f"projects/28305642840/locations/us/collections/default_collection/engines/{engine_id}"
url = f"https://us-discoveryengine.googleapis.com/v1alpha/{engine_name}/assistants/default_assistant/agents"

payload = {
    "displayName": "ADS Field Operations Assistant",
    "description": "Central Incident Command Assistant for the Alaska Department of Snow (ADS). Coordinates plow dispatch, road closures, and avalanche safety.",
    "icon": {
        "uri": "https://fonts.gstatic.com/s/i/short-term/release/googlesymbols/smart_toy/default/24px.svg"
    },
    "adk_agent_definition": {
        "tool_settings": {
            "tool_description": "Use for Alaska Department of Snow operations, winter storm plow tracking, mountain pass road conditions, and emergency avalanche closures."
        },
        "provisioned_reasoning_engine": {
            "reasoning_engine": "projects/28305642840/locations/us-central1/reasoningEngines/1560162194715312128"
        }
    }
}

resp = requests.post(url, headers=headers, json=payload)
print(f"Status: {resp.status_code}")
print(f"Response: {resp.text}")
