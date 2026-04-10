import requests
import time
from django.conf import settings

def get_gemini_response(prompt):
    api_key = getattr(settings, 'GEMINI_API_KEY', None)
    if not api_key:
        return "System Warning: Gemini API Key is missing. Please configure it in .env file."

    models_to_try = ["gemini-2.5-flash", "gemini-2.0-flash"]
    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    last_error = ""

    for model in models_to_try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        for attempt in range(2):  # Try 2 times per model
            try:
                response = requests.post(url, json=payload, timeout=15)
                if response.status_code == 200:
                    data = response.json()
                    return data.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "Failed to parse API response details.")
                elif response.status_code == 503:
                    last_error = f"API System Overloaded (HTTP 503) on {model}"
                    time.sleep(2) # 503 aye tou 2 second wait kar k dobara try karo
                    continue
                else:
                    last_error = f"API Verification Error: HTTP {response.status_code} - {response.text}"
                    break
            except Exception as e:
                last_error = f"Error contacting AI Service timeout: {str(e)}"
                break
                
    return f"Maazrat! API abhi bohot busy hai. Please 10-15 seconds baad dobara try karein. (Majeed Tafseel: {last_error})"
