import os
from openai import OpenAI

from openai import OpenAI

client = OpenAI(api_key="api_key")

def summarize_text(text, max_input_chars=5000, max_tokens=400):
    truncated_text = text[:max_input_chars]
    if not truncated_text.strip():
        return "Error: No input text provided."

    prompt = f"Summarize the following text into 6 bullet points:\n\n{truncated_text}"

    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=max_tokens
        )

        if response.choices and len(response.choices) > 0:
            return response.choices[0].message.content.strip()
        else:
            return "Error: No summary returned by the API."

    except Exception as e:
        return f"Error: {e}"
