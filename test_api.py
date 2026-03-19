import os
import sys
sys.path.insert(0, '.')

from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv('../.env')

api_key = os.getenv('GEMINI_API_KEY')
print(f"API Key loaded: {api_key[:10]}...")

genai.configure(api_key=api_key)
model = genai.GenerativeModel("gemini-3.1-flash-lite-preview")

test_prompt = "Say 'Hello! API connection successful.' and nothing else."

try:
    response = model.generate_content(test_prompt)
    print(f"\nAPI Response: {response.text}")
    print("\nAPI connection works!")
except Exception as e:
    print(f"\nAPI Error: {e}")
