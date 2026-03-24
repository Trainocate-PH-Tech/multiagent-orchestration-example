from openai import OpenAI
from app.config import OPENAI_API_KEY

class LLMClient:

    def __init__(self):
        self.client = OpenAI(api_key=OPENAI_API_KEY)

    def invoke(self, prompt: str):
        response = self.client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[{"role": "user", "content": prompt}],
        )
        return response.choices[0].message.content
