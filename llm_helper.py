import time
import streamlit as st
from google import genai
from google.genai import types
from google.genai.errors import ClientError, ServerError

FALLBACK_MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.5-flash",
    "gemini-3-flash-preview",
]

def generate_structured(client: genai.Client, contents: str, system_instruction: str, response_schema):
    """Tries each model in FALLBACK_MODELS, skipping 404s and retrying 503 overload spikes."""
    for model_name in FALLBACK_MODELS:
        for _ in range(2):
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
            except ClientError as e:
                # If a model name isn't available for this API key (404), skip straight to the next model
                if getattr(e, "code", None) == 404:
                    break
                raise e
            except ServerError as e:
                # If 503 (overloaded) or 500, wait 2 seconds and retry / switch model
                if getattr(e, "code", None) in (500, 503):
                    time.sleep(2)
                    continue
                raise e

    st.error("⚠️ Could not reach an available Gemini model. Wait ~15 seconds and try again, or verify your GEMINI_API_KEY in .env.")
    st.stop()