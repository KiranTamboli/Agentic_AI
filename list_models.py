import os
from google import genai
from dotenv import load_dotenv

load_dotenv()
client = genai.Client()

print("Available Models:")
try:
    for model in client.models.list():
        print(f"Name: {model.name}")
except Exception as e:
    print(f"Error listing models: {e}")
