
import os
import requests
import sys

TOKEN = os.environ.get("PINTEREST_ACCESS_TOKEN")

if not TOKEN:
    print("ERROR: PINTEREST_ACCESS_TOKEN is missing")
    sys.exit(1)

url = "https://api.pinterest.com/v5/boards"

response = requests.get(
    url,
    headers={
        "Authorization": f"Bearer {TOKEN}",
        "Accept": "application/json"
    },
    params={"page_size": 100},
    timeout=30
)

print("HTTP:", response.status_code)

if response.status_code != 200:
    print("Pinterest API error:", response.text)
    sys.exit(1)

boards = response.json().get("items", [])

if not boards:
    print("No boards found.")
    sys.exit(0)

for board in boards:
    print("-" * 40)
    print("Board name:", board.get("name"))
    print("PINTEREST_BOARD_ID:", board.get("id"))
  
