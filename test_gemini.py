
import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import errors

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise SystemExit("GEMINI_API_KEY missing from .env")

client = genai.Client(api_key=api_key)

for attempt in range(1, 4):
    try:
        print(f"Gemini attempt {attempt}/3...")

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents="Reply with only the word SUCCESS."
        )

        print("\nAI RESPONSE:")
        print(response.text)
        print("\nGEMINI CONNECTION SUCCESSFUL!")
        break

    except errors.APIError as error:
        print(f"Gemini API error: {error}")

        if attempt < 3:
            print("Retrying in 5 seconds...")
            time.sleep(5)
        else:
            print("All attempts failed.")
