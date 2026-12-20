
from groq import Groq
from config import GROQ_API_KEY, GROQ_MODEL

client = Groq(api_key=GROQ_API_KEY)


def generate_response(
    system_prompt,
    user_prompt,
    temperature=0.2,
    max_tokens=1500
):
    response = client.chat.completions.create(
        model=GROQ_MODEL,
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

    return response.choices[0].message.content.strip()


def test_groq_connection():
    result = generate_response(
        system_prompt="You are a helpful educational assistant.",
        user_prompt="Reply with exactly: MedLens AI is connected.",
        max_tokens=50
    )

    return result
