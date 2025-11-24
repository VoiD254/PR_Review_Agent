from typing import List, Dict, Any
from abc import ABC, abstractmethod

class LLMBase(ABC):
    """
    Abstract base class for all LLM providers.
    Fast Mode and Deep Mode agents call ONLY this interface.
    """

    @abstractmethod
    async def acompletion(
        self,
        messages: List[Dict[str, str]],
        **kwargs: Any
    ) -> str:
        """
        Asynchronous chat completion.
        Input: list of {"role": "system|user|assistant", "content": "..."}
        Output: raw string response (LLM output text)
        """
        pass