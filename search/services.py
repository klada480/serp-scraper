import requests
from django.conf import settings

SERPER_URL = "https://google.serper.dev/search"


def fetch_results(query):
    headers = {
        "X-API-KEY": settings.SERPER_API_KEY,
        "Content-Type": "application/json",
    }
    payload = {
        "q": query,
        "gl": "cz",
        "hl": "cs",
    }
    response = requests.post(SERPER_URL, headers=headers, json=payload, timeout=10)
    response.raise_for_status()
    return response.json()

def extract_organic(data):
    results = []
    for item in data.get("organic", []):
        results.append({
            "position": item.get("position"),
            "title": item.get("title"),
            "link": item.get("link"),
            "snippet": item.get("snippet", ""),
        })
    return results