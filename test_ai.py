
import json
from urllib.request import Request, urlopen

# 1. Ollama API address
OLLAMA_URL = "http://localhost:11434/api/generate"

# 2. Incident information for investigation
payload = {
    "model": "qwen3:4b",
    "prompt": """
    A payment service is returning HTTP 500 errors.
    Logs show database connection timeouts.

    Explain:
    1. What failure have we observed?
    2. What are the possible causes?
    3. What additional evidence is needed?

    Do not claim a confirmed root cause
    without sufficient evidence.
    """,
    "stream": False
}

# 3. Convert Python dictionary into JSON
data = json.dumps(payload).encode("utf-8")

# 4. Prepare HTTP request
request = Request(
    OLLAMA_URL,
    data=data,
    headers={"Content-Type": "application/json"}
)

# 5. Send request to Ollama
with urlopen(request, timeout=120) as response:
    result = json.loads(response.read().decode("utf-8"))

# 6. Display AI response
print("\n===== AI INCIDENT INVESTIGATION =====\n")
print(result["response"])

