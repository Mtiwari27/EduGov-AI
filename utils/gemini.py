from google import genai
from utils.config import GOOGLE_API_KEY, GEMINI_MODEL


def ask_gemini(prompt: str) -> str:
    """Call Gemini only when the user submits a document question."""
    if not GOOGLE_API_KEY:
        raise RuntimeError("GOOGLE_API_KEY is missing. Add it to your .env file or Streamlit secrets.")
    client = genai.Client(api_key=GOOGLE_API_KEY)
    response = client.models.generate_content(model=GEMINI_MODEL, contents=prompt)
    answer = getattr(response, "text", None)
    if not answer:
        raise RuntimeError("Gemini returned an empty response. Please try again.")
    return answer.strip()
