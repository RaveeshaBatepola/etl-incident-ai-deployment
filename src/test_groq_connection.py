

import os
import ssl

import httpx
import truststore

from dotenv import load_dotenv
from groq import Groq

load_dotenv()


def test_connection():

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY is not configured.")

    model = os.getenv(
        "GROQ_MODEL",
        "openai/gpt-oss-120b"
    )

    # Use operating system trusted certificates
    ssl_context = truststore.SSLContext(
        ssl.PROTOCOL_TLS_CLIENT
    )

    # Create a secure HTTP client
    http_client = httpx.Client(
        verify=ssl_context,
        timeout=30.0
    )

    with Groq(
        api_key=api_key,
        http_client=http_client,
        timeout=30.0,
        max_retries=0
    ) as client:

        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an ETL incident analysis assistant. "
                        "Provide concise technical explanations."
                    )
                },
                {
                    "role": "user",
                    "content": (
                        "Explain this synthetic ETL error "
                        "in one sentence: "
                        "Database connection timed out."
                    )
                }
            ],
            temperature=0.1,
            max_completion_tokens=500
        )

        result = response.choices[0].message.content

    if not result or not result.strip():
        raise ValueError("Empty foundation model response.")

    print("\nGROQ FOUNDATION MODEL TEST")
    print("=" * 50)
    print(f"Model: {model}")
    print("SSL verification: ENABLED")
    print("Connection status: SUCCESS")
    print(f"Response: {result}")
    print("=" * 50)
    print("FOUNDATION MODEL INVOCATION SUCCESSFUL")


if __name__ == "__main__":

    try:
        test_connection()

    except Exception as error:
        print(f"Groq connection failed: {error}")
        print(f"Error type: {type(error).__name__}")
        print(f"Underlying cause: {error.__cause__!r}")
        raise SystemExit(1)
