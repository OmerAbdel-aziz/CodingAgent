import os
from dotenv import load_dotenv
from google import genai
import argparse
from google.genai import types



load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)
parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()
messages = [types.Content(role="user", parts=[types.Part(text=args.prompt)])]

def main():
    if api_key:
        print("GEMINI_API_KEY loaded successfully.")
    else:
        raise RuntimeError("GEMINI_API_KEY not found.")
    user_prompt = "Why is Boot.dev such a great place to learn backend development? Use one paragraph maximum."
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        
    )


    if response.usage_metadata is not None:
        
        print("Response:", response.text)
    if response.usage_metadata is not None and args.verbose == True:
        print('User prompt:', user_prompt)
        print('Prompt tokens:', response.usage_metadata.prompt_token_count)
        print('Response tokens:', response.usage_metadata.candidates_token_count)
        print("Response:", response.text)
    else:
        raise RuntimeError("API Call Failed")

if __name__ == "__main__":
    main()
