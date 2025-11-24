from typing import List, Dict, Any
from app.llm.base import LLMBase
from app.config import settings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage
import traceback

class GeminiClient(LLMBase):
    def __init__(self, model: str = None):
        self.model_name = model or settings.GEMINI_MODEL
        self.client = ChatGoogleGenerativeAI(
            model=self.model_name,
            api_key=settings.GEMINI_API_KEY,
            temperature=0.0,
        )

    async def acompletion(self, messages: List[Dict[str, str]], **kwargs: Any) -> str:
        """Convert simple dict messages → LangChain BaseMessages and invoke model."""

        try:
            formatted_messages = []
            for m in messages:
                if m["role"] == "system":
                    formatted_messages.append(SystemMessage(content=m["content"]))
                elif m["role"] == "user":
                    formatted_messages.append(HumanMessage(content=m["content"]))
                else:
                    raise ValueError(f"Unsupported message role: {m['role']}")

            response = await self.client.ainvoke(formatted_messages)
            return response.content

        except Exception as e:
            print("GeminiClient Error:", e)
            traceback.print_exc()
            raise RuntimeError(f"Gemini API Error: {str(e)}")
