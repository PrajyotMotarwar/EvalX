"""Provider-neutral, retrying LLM clients."""
import asyncio, os
from dotenv import load_dotenv
from tenacity import retry, stop_after_attempt, wait_exponential
load_dotenv()

class ModelClient:
    @staticmethod
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=12))
    def generate(prompt: str, model_name: str) -> str:
        if model_name.startswith("gpt"):
            from openai import OpenAI
            key = os.getenv("OPENAI_API_KEY")
            if not key: raise ValueError("OPENAI_API_KEY is not configured")
            return OpenAI(api_key=key).chat.completions.create(model=model_name, messages=[{"role":"user","content":prompt}], timeout=60).choices[0].message.content or ""
        if model_name.startswith("claude"):
            import anthropic
            key = os.getenv("ANTHROPIC_API_KEY")
            if not key: raise ValueError("ANTHROPIC_API_KEY is not configured")
            return anthropic.Anthropic(api_key=key).messages.create(model=model_name, max_tokens=1024, messages=[{"role":"user","content":prompt}]).content[0].text
        if model_name.startswith("gemini"):
            import google.generativeai as genai
            key = os.getenv("GEMINI_API_KEY")
            if not key: raise ValueError("GEMINI_API_KEY is not configured")
            genai.configure(api_key=key)
            return genai.GenerativeModel(model_name).generate_content(prompt).text
        raise ValueError("Use a supported gpt, claude, or gemini model name")

    @staticmethod
    async def generate_async(prompt: str, model_name: str) -> str:
        return await asyncio.to_thread(ModelClient.generate, prompt, model_name)
