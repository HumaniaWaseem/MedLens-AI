
from groq import Groq, RateLimitError
from config import GROQ_API_KEY, GROQ_MODEL, GROQ_MODELS

client = Groq(api_key=GROQ_API_KEY)


def generate_response(
    system_prompt,
    user_prompt,
    temperature=0.2,
    max_tokens=1500
):
    models_to_try = GROQ_MODELS
    last_error = None

    for model in models_to_try:
        try:
            print(f"Trying Groq model: {model}")

            response = client.chat.completions.create(
                model=model,
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": user_prompt
                    }
                ],
                temperature=temperature,
                max_completion_tokens=max_tokens
            )

            print(f"Successful model: {model}")

            return response.choices[0].message.content.strip()

        except RateLimitError as error:
            print(f"Rate limit reached for {model}. Trying next model.")
            last_error = error
            continue

    raise last_error


def test_groq_connection():
    result = generate_response(
        system_prompt="You are a helpful educational assistant.",
        user_prompt="Reply with exactly: MedLens AI is connected.",
        max_tokens=50
    )

    return result

