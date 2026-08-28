import httpx

api_key = "pBYhhZT7B3Z0rgZgKrvVg48Qh1XQLdJS"
base_url = "https://api.mistral.ai/v1"
model = "mistral-small-latest"

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

payload = {
    "model": model,
    "messages": [
        {"role": "user", "content": "Say hello"}
    ],
    "max_tokens": 10
}

try:
    response = httpx.post(f"{base_url}/chat/completions", json=payload, headers=headers, timeout=10.0)
    print("Status code:", response.status_code)
    print("Response:", response.text)
except Exception as e:
    print("Error:", e)
