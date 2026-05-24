import requests
import os
from dotenv import load_dotenv

load_dotenv()

HUBSPOT_ACCESS_TOKEN = os.getenv("HUBSPOT_ACCESS_TOKEN")

def create_task(task_name):

    url = "https://api.hubapi.com/crm/v3/objects/tasks"

    headers = {
        "Authorization": f"Bearer {HUBSPOT_ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }

    payload = {
        "properties": {
            "hs_task_subject": task_name,
            "hs_task_status": "NOT_STARTED",
            "hs_timestamp": "2026-05-24T12:00:00Z"
        }
    }

    response = requests.post(
        url,
        headers=headers,
        json=payload
    )

    print(response.status_code)
    print(response.text)