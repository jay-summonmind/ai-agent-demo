import uuid
import httpx

url = "https://api.liveavatar.com/v2/embeddings"
key = "53504e25-d13f-477c-a50f-0793e8d964ac"
headers = {"X-API-KEY": key, "Content-Type": "application/json"}
payload = {
    "avatar_id": "513fd1b7-7ef9-466d-9af2-344e51eeb833",
    "context_id": str(uuid.uuid4()),
    "is_sandbox": True,
    "voice_id": "4f3b1e99-b580-4f05-9b67-a5f585be0232",
}
print('REQUEST', payload)
with httpx.Client(timeout=30) as client:
    resp = client.post(url, headers=headers, json=payload)
    print('STATUS', resp.status_code)
    print(resp.text)
