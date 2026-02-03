"""
LLM Client for managing connections to NGC and NIM endpoints
"""
import os
from typing import List, Dict, Optional
import httpx
from dotenv import load_dotenv

load_dotenv()


class LLMClient:
    """Client for interacting with NGC and NIM LLM endpoints"""
    
    def __init__(self):
        self.ngc_api_key = os.getenv("NGC_API_KEY")
        self.ngc_base_url = os.getenv("NGC_BASE_URL", "https://integrate.api.nvidia.com/v1")
        self.ngc_model = os.getenv("NGC_MODEL_NAME", "meta/llama3-70b-instruct")
        
        self.nim_base_url = os.getenv("NIM_BASE_URL", "http://localhost:8000/v1")
        self.nim_model = os.getenv("NIM_MODEL_NAME", "meta/llama3-8b-instruct")
    
    async def get_completion(
        self,
        message: str,
        system_message: str,
        endpoint_type: str = "ngc",
        conversation_history: List[Dict] = None,
        temperature: float = 0.7,
        max_tokens: int = 1024
    ) -> str:
        """
        Get completion from either NGC or NIM endpoint
        
        Args:
            message: User message
            system_message: System prompt
            endpoint_type: "ngc" or "nim"
            conversation_history: Previous conversation messages
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
        
        Returns:
            Generated response text
        """
        if endpoint_type == "ngc":
            return await self._get_ngc_completion(
                message, system_message, conversation_history, temperature, max_tokens
            )
        elif endpoint_type == "nim":
            return await self._get_nim_completion(
                message, system_message, conversation_history, temperature, max_tokens
            )
        else:
            raise ValueError(f"Unknown endpoint type: {endpoint_type}")
    
    async def _get_ngc_completion(
        self,
        message: str,
        system_message: str,
        conversation_history: List[Dict],
        temperature: float,
        max_tokens: int
    ) -> str:
        """Get completion from NGC endpoint"""
        if not self.ngc_api_key:
            raise ValueError("NGC_API_KEY not configured")
        
        # Build messages array
        messages = [{"role": "system", "content": system_message}]
        
        # Add conversation history
        if conversation_history:
            messages.extend(conversation_history)
        
        # Add current message
        messages.append({"role": "user", "content": message})
        
        # Make API request
        async with httpx.AsyncClient(timeout=60.0) as client:
            headers = {
                "Authorization": f"Bearer {self.ngc_api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": self.ngc_model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens
            }
            
            response = await client.post(
                f"{self.ngc_base_url}/chat/completions",
                headers=headers,
                json=payload
            )
            
            response.raise_for_status()
            result = response.json()
            
            return result["choices"][0]["message"]["content"]
    
    async def _get_nim_completion(
        self,
        message: str,
        system_message: str,
        conversation_history: List[Dict],
        temperature: float,
        max_tokens: int
    ) -> str:
        """Get completion from local NIM endpoint"""
        # Build messages array
        messages = [{"role": "system", "content": system_message}]
        
        # Add conversation history
        if conversation_history:
            messages.extend(conversation_history)
        
        # Add current message
        messages.append({"role": "user", "content": message})
        
        # Make API request (NIM typically uses OpenAI-compatible API)
        async with httpx.AsyncClient(timeout=60.0) as client:
            headers = {
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": self.nim_model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens
            }
            
            response = await client.post(
                f"{self.nim_base_url}/chat/completions",
                headers=headers,
                json=payload
            )
            
            response.raise_for_status()
            result = response.json()
            
            return result["choices"][0]["message"]["content"]
