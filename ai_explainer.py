import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


def explain_error(code: str, error: str) -> str:
    prompt = f"""
You are an expert JavaScript mentor.

Analyze this JavaScript code and runtime error.

CODE:
{code}

ERROR:
{error}

Provide a concise answer of what actually happend or how to solve it

Keep explanations beginner friendly.
"""
    print("Calling Gemini...")
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    return response.text