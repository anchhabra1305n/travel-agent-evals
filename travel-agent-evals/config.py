import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

AGENT_MODEL = os.getenv("AGENT_MODEL", "gpt-4.1-mini")
JUDGE_MODEL = os.getenv("JUDGE_MODEL", "gpt-4.1")

if not OPENAI_API_KEY or OPENAI_API_KEY == "your_api_key_here":
    raise ValueError(
        "OPENAI_API_KEY is missing or still set to the placeholder value. "
        "Add a valid API key to your .env file."
    )
