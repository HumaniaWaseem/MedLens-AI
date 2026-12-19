
import os
from google.colab import userdata

def get_secret(name):
    try:
        value = userdata.get(name)
        if not value:
            raise ValueError(f"{name} is missing from Colab Secrets.")
        return value
    except Exception as error:
        raise ValueError(f"Unable to load {name} from Colab Secrets.") from error


GROQ_API_KEY = get_secret("GROQ_API_KEY")

SUPABASE_URL = get_secret("SUPABASE_URL")
SUPABASE_KEY = get_secret("SUPABASE_KEY")

GROQ_MODEL = "openai/gpt-oss-120b"

APP_NAME = "MedLens AI"

MAX_REPORT_CHARACTERS = 30000
