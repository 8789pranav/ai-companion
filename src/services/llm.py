"""
OpenAI LLM Service - Streaming Text Generation

This service ONLY handles LLM text generation.
Persona and context are injected by the orchestrator.
"""

import os
import asyncio
import logging
from typing import AsyncGenerator, Optional
from openai import AsyncOpenAI

logger = logging.getLogger("llm")


class OpenAILLM:
    """Streaming LLM using OpenAI"""
    
    def __init__(self, model: str = "gpt-4o-mini"):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY not set")
        
        self.client = AsyncOpenAI(api_key=api_key)
        self.model = model
    
    async def generate_stream(
        self,
        system_prompt: str,
        user_message: str,
        context_messages: Optional[list] = None,
        temperature: float = 0.8,
    ) -> AsyncGenerator[str, None]:
        """
        Generate streaming response from LLM
        
        Args:
            system_prompt: The persona/system instructions
            user_message: Current user input
            context_messages: Previous conversation history
            temperature: Creativity (0.8 for natural conversation)
            
        Yields:
            Text chunks as they arrive
        """
        # Build messages
        messages = [{"role": "system", "content": system_prompt}]
        
        # Add context (recent history)
        if context_messages:
            for msg in context_messages[-6:]:  # Last 3 turns
                messages.append(msg)
        
        # Add current user message
        messages.append({"role": "user", "content": user_message})
        
        logger.info(f"LLM request: {user_message[:50]}...")
        
        try:
            # Stream the response
            stream = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=150,  # Short responses for voice
                stream=True,
            )
            
            full_response = ""
            async for chunk in stream:
                if chunk.choices[0].delta.content:
                    text = chunk.choices[0].delta.content
                    full_response += text
                    yield text
            
            logger.info(f"LLM response: {full_response}")
            
        except Exception as e:
            logger.error(f"LLM error: {e}")
            yield "Sorry jaan, kuch problem ho gayi. Ek baar phir bolo na?"
    
    async def generate(
        self,
        system_prompt: str,
        user_message: str,
        context_messages: Optional[list] = None,
    ) -> str:
        """Non-streaming version - returns full response"""
        full_response = ""
        async for chunk in self.generate_stream(
            system_prompt, user_message, context_messages
        ):
            full_response += chunk
        return full_response


# Simple test
if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    
    from persona import get_system_prompt
    
    async def test():
        llm = OpenAILLM()
        
        system = get_system_prompt()
        
        test_messages = [
            "Hi Priya!",
            "I missed you",
            "How are you?",
        ]
        
        for msg in test_messages:
            print(f"\nUser: {msg}")
            print("Priya: ", end="", flush=True)
            
            async for chunk in llm.generate_stream(system, msg):
                print(chunk, end="", flush=True)
            print()
    
    asyncio.run(test())
