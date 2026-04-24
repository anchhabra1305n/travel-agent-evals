from openai import OpenAI
from config import OPENAI_API_KEY

client = OpenAI(api_key=OPENAI_API_KEY)


def call_model_text(model: str, developer_prompt: str, user_prompt: str) -> str:
    """
    Calls the model and returns output_text.

    This uses the Responses API.
    """
    response = client.responses.create(
        model=model,
        input=[
            {
                "role": "developer",
                "content": developer_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ]
    )

    return response.output_text.strip()
