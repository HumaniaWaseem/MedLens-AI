
import streamlit as st

def get_secret(name):
    try:
        value = st.secrets[name]
        if not value:
            raise ValueError(f"{name} is missing from Streamlit Secrets.")
        return value
    except Exception as error:
        raise ValueError(
            f"Unable to load {name} from Streamlit Secrets."
        ) from error


GROQ_API_KEY = get_secret("GROQ_API_KEY")

SUPABASE_URL = get_secret("SUPABASE_URL")
SUPABASE_KEY = get_secret("SUPABASE_KEY")


GROQ_MODEL = "openai/gpt-oss-20b"

GROQ_MODELS = [
    "openai/gpt-oss-20b",
    "qwen/qwen3.8-27b",
    "allam-2-7b"
]


APP_NAME = "MedLens AI"

MAX_REPORT_CHARACTERS = 30000
