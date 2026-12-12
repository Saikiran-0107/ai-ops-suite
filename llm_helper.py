import time
import streamlit as st
from google import genai
from google.genai import types
from google.genai.errors import ServerError, ClientError

# Current active Gemini models
FALLBACK_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
]

def generate_structured(client: genai.Client, contents: str, system_instruction: str, response_schema):
    """Tries each active model with retries if a 503 overload occurs."""
    for model_name in FALLBACK_MODELS:
        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        response_mime_type="application/json",
                        response_schema=response_schema,
                    ),
                )
                return response.text
            except ServerError as e:
                if getattr(e, "code", None) in (500, 503):
                    time.sleep(2)
                    continue
                raise e
            except ClientError as e:
                # If a model name returns 404 Not Found, skip to the next model
                if getattr(e, "code", None) == 404:
                    break
                raise e

    st.error("⚠️ Could not reach an available Gemini model right now. Please try again in a few seconds.")
    st.stop()