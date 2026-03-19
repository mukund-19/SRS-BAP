import os
import sys
sys.path.insert(0, '.')

from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv('../.env')

api_key = os.getenv('GEMINI_API_KEY')
print(f"API Key loaded: {api_key[:10]}...")

genai.configure(api_key=api_key)

print("\nAvailable models:")
for model in genai.list_models():
    if 'generateContent' in model.supported_generation_methods:
        print(f"  - {model.name}")
