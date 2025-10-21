import os
import requests
from dotenv import load_dotenv

load_dotenv()

token = os.getenv('FIGMA_TOKEN')

if not token:
    print("❌ No token found in .env")
    exit(1)

print(f"✅ Token found: {token[:20]}...")
print("\nTesting Figma API access...")

# Test API connection
headers = {'X-Figma-Token': token}
response = requests.get('https://api.figma.com/v1/me', headers=headers)

if response.status_code == 200:
    data = response.json()
    print(f"✅ Token is valid!")
    print(f"   User: {data.get('email', 'Unknown')}")
    print(f"   Account: {data.get('handle', 'Unknown')}")
else:
    print(f"❌ Token test failed: {response.status_code}")
    print(f"   Error: {response.text}")