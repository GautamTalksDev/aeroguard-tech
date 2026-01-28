"""
OpenRouter Client Module
A robust client for interacting with OpenRouter API with timeout, retry, and error handling
"""
import os
import json
import asyncio
import time
from typing import Dict, List, Any, Optional
from datetime import datetime
import httpx
<<<<<<< HEAD
"""
OpenRouter API client for LLM calls
"""
import httpx
import os
from typing import Dict, Any, Optional, List
from datetime import datetime
import json

# Import from core.config instead of old config
from core.config import config
=======
from config import config
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019


class OpenRouterError(Exception):
    """Custom error for OpenRouter API calls"""
    def __init__(self, message: str, status_code: Optional[int] = None, response_data: Optional[Dict] = None):
        self.message = message
        self.status_code = status_code
        self.response_data = response_data
        super().__init__(self.message)
    
    def __str__(self):
        base_msg = f"OpenRouter API Error: {self.message}"
        if self.status_code:
            base_msg += f" (Status: {self.status_code})"
        if self.response_data:
            base_msg += f" | Response: {json.dumps(self.response_data)[:200]}"
        return base_msg


class OpenRouterClient:
    """Client for OpenRouter API with timeout, retry, and proper error handling"""
    
    BASE_URL = "https://openrouter.ai/api/v1"
    DEFAULT_TIMEOUT = 10.0  # 10 seconds
    MAX_RETRIES = 2
    RETRY_BACKOFF_BASE = 1.0  # Base delay in seconds
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize OpenRouter client
        
        Args:
            api_key: OpenRouter API key. If None, uses OPENROUTER_API_KEY from config
        """
        self.api_key = api_key or config.OPENROUTER_API_KEY
        if not self.api_key:
            raise OpenRouterError(
                "OpenRouter API key is required. Set OPENROUTER_API_KEY environment variable or pass api_key parameter."
            )
        
        self.client = httpx.AsyncClient(
            base_url=self.BASE_URL,
            timeout=self.DEFAULT_TIMEOUT,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "HTTP-Referer": os.getenv("OPENROUTER_REFERER", "https://github.com/aeroguard"),
                "X-Title": os.getenv("OPENROUTER_TITLE", "AeroGuard API"),
                "Content-Type": "application/json"
            }
        )
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()
    
    async def chat_completion(
        self,
        model: str,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 4096,
        timeout: float = DEFAULT_TIMEOUT,
        retries: int = MAX_RETRIES
    ) -> Dict[str, Any]:
        """
        Create a chat completion with timeout, retry, and error handling
        
        Args:
            model: Model identifier (e.g., "anthropic/claude-3.5-sonnet")
            messages: List of message dicts with "role" and "content"
            temperature: Sampling temperature (0-2)
            max_tokens: Maximum tokens to generate
            timeout: Request timeout in seconds (default: 10s)
            retries: Number of retry attempts (default: 2)
        
        Returns:
            Dict with:
                - content: str - Parsed content from response
                - metadata: Dict with model, latency_ms, tokens_used, etc.
        
        Raises:
            OpenRouterError: Wrapped error with actionable message
        """
        request_data = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        last_error = None
        
        for attempt in range(retries + 1):
            try:
                start_time = time.time()
                
                # Create request with timeout
                response = await asyncio.wait_for(
                    self.client.post(
                        "/chat/completions",
                        json=request_data,
                        timeout=timeout
                    ),
                    timeout=timeout
                )
                
                latency_ms = (time.time() - start_time) * 1000
                
                # Check HTTP status
                if response.status_code != 200:
                    error_data = None
                    try:
                        error_data = response.json()
                    except:
                        error_data = {"error": response.text}
                    
                    error_msg = self._format_error_message(response.status_code, error_data)
                    
                    # Don't retry on client errors (4xx) except 429 (rate limit)
                    if 400 <= response.status_code < 500 and response.status_code != 429:
                        raise OpenRouterError(
                            error_msg,
                            status_code=response.status_code,
                            response_data=error_data
                        )
                    
                    # Retry on server errors (5xx) and rate limits (429)
                    last_error = OpenRouterError(
                        error_msg,
                        status_code=response.status_code,
                        response_data=error_data
                    )
                    
                    if attempt < retries:
                        backoff_delay = self.RETRY_BACKOFF_BASE * (2 ** attempt)
                        await asyncio.sleep(backoff_delay)
                        continue
                    else:
                        raise last_error
                
                # Parse successful response
                response_data = response.json()
                
                # Extract content
                if "choices" not in response_data or len(response_data["choices"]) == 0:
                    raise OpenRouterError(
                        "Invalid response format: missing 'choices' field",
                        response_data=response_data
                    )
                
                content = response_data["choices"][0].get("message", {}).get("content", "")
                
                # Extract metadata
                usage = response_data.get("usage", {})
                model_used = response_data.get("model", model)
                
                metadata = {
                    "model": model_used,
                    "latency_ms": round(latency_ms, 2),
                    "tokens_prompt": usage.get("prompt_tokens", 0),
                    "tokens_completion": usage.get("completion_tokens", 0),
                    "tokens_total": usage.get("total_tokens", 0),
                    "finish_reason": response_data["choices"][0].get("finish_reason", "unknown"),
                    "raw_response": response_data  # Include full response for debugging
                }
                
                return {
                    "content": content,
                    "metadata": metadata
                }
                
            except asyncio.TimeoutError:
                error_msg = f"Request timeout after {timeout}s. The model may be overloaded or your request is too complex."
                last_error = OpenRouterError(error_msg)
                
                if attempt < retries:
                    backoff_delay = self.RETRY_BACKOFF_BASE * (2 ** attempt)
                    await asyncio.sleep(backoff_delay)
                    continue
                else:
                    raise last_error
            
            except httpx.HTTPError as e:
                error_msg = f"HTTP error: {str(e)}. Check your network connection and API key."
                last_error = OpenRouterError(error_msg)
                
                if attempt < retries:
                    backoff_delay = self.RETRY_BACKOFF_BASE * (2 ** attempt)
                    await asyncio.sleep(backoff_delay)
                    continue
                else:
                    raise last_error
            
            except OpenRouterError:
                # Re-raise OpenRouterError (already wrapped)
                raise
            
            except Exception as e:
                error_msg = f"Unexpected error: {str(e)}. This may indicate an issue with the OpenRouter API or your request format."
                last_error = OpenRouterError(error_msg)
                
                if attempt < retries:
                    backoff_delay = self.RETRY_BACKOFF_BASE * (2 ** attempt)
                    await asyncio.sleep(backoff_delay)
                    continue
                else:
                    raise last_error
        
        # Should never reach here, but just in case
        if last_error:
            raise last_error
        raise OpenRouterError("Unknown error occurred")
    
    def _format_error_message(self, status_code: int, error_data: Optional[Dict]) -> str:
        """Format error message based on status code and error data"""
        if error_data and "error" in error_data:
            error_info = error_data["error"]
            if isinstance(error_info, dict):
                error_msg = error_info.get("message", str(error_info))
            else:
                error_msg = str(error_info)
        else:
            error_msg = "Unknown error"
        
        # Add actionable guidance based on status code
        if status_code == 401:
            return f"Authentication failed: {error_msg}. Check that your OPENROUTER_API_KEY is correct and active."
        elif status_code == 403:
            return f"Access forbidden: {error_msg}. Your API key may not have access to this model or endpoint."
        elif status_code == 429:
            return f"Rate limit exceeded: {error_msg}. Wait a moment and retry, or upgrade your OpenRouter plan."
        elif status_code == 400:
            return f"Invalid request: {error_msg}. Check your request parameters (model, messages, etc.)."
        elif status_code >= 500:
            return f"OpenRouter server error: {error_msg}. This is likely a temporary issue, please retry."
        else:
            return f"API error ({status_code}): {error_msg}"


# Convenience function for easy usage
async def openrouter_chat(
    model: str,
    messages: List[Dict[str, str]],
    temperature: float = 0.7,
    max_tokens: int = 4096,
    api_key: Optional[str] = None,
    timeout: float = 10.0,
    retries: int = 2
) -> Dict[str, Any]:
    """
    Convenience function for OpenRouter chat completion
    
    Args:
        model: Model identifier
        messages: List of message dicts
        temperature: Sampling temperature
        max_tokens: Maximum tokens
        api_key: Optional API key (uses config if not provided)
        timeout: Request timeout
        retries: Number of retries
    
    Returns:
        Dict with 'content' and 'metadata' keys
    """
    async with OpenRouterClient(api_key=api_key) as client:
        return await client.chat_completion(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            timeout=timeout,
            retries=retries
        )

