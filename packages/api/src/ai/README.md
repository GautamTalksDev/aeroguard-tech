# OpenRouter Client Module

A robust, production-ready client for interacting with the OpenRouter API.

## Features

- ✅ **Timeout handling** (10s default, configurable)
- ✅ **Automatic retries** (2 retries with exponential backoff)
- ✅ **Typed errors** (OpenRouterError with actionable messages)
- ✅ **Proper headers** (Authorization, Referer, Title)
- ✅ **Metadata extraction** (model used, latency, token usage)
- ✅ **Never throws raw errors** (all errors wrapped in OpenRouterError)

## Usage

### Basic Usage

```python
from src.ai.openrouter_client import OpenRouterClient, OpenRouterError

async def example():
    try:
        async with OpenRouterClient() as client:
            result = await client.chat_completion(
                model="anthropic/claude-3.5-sonnet",
                messages=[
                    {"role": "user", "content": "Hello, world!"}
                ],
                temperature=0.7,
                max_tokens=100
            )
            
            print(f"Content: {result['content']}")
            print(f"Model: {result['metadata']['model']}")
            print(f"Latency: {result['metadata']['latency_ms']}ms")
            
    except OpenRouterError as e:
        print(f"Error: {e}")
```

### Convenience Function

```python
from src.ai.openrouter_client import openrouter_chat

async def example():
    result = await openrouter_chat(
        model="anthropic/claude-3.5-sonnet",
        messages=[{"role": "user", "content": "Hello!"}],
        temperature=0.7,
        max_tokens=100
    )
    
    print(result['content'])
```

### Error Handling

```python
from src.ai.openrouter_client import OpenRouterClient, OpenRouterError

async def example():
    try:
        async with OpenRouterClient() as client:
            result = await client.chat_completion(...)
    except OpenRouterError as e:
        # All errors are wrapped in OpenRouterError
        print(f"Status: {e.status_code}")
        print(f"Message: {e.message}")
        print(f"Response: {e.response_data}")
```

## API Reference

### OpenRouterClient

#### `chat_completion(model, messages, temperature=0.7, max_tokens=4096, timeout=10.0, retries=2)`

**Parameters:**
- `model` (str): Model identifier (e.g., "anthropic/claude-3.5-sonnet")
- `messages` (List[Dict]): List of message dicts with "role" and "content"
- `temperature` (float): Sampling temperature (0-2), default 0.7
- `max_tokens` (int): Maximum tokens to generate, default 4096
- `timeout` (float): Request timeout in seconds, default 10.0
- `retries` (int): Number of retry attempts, default 2

**Returns:**
```python
{
    "content": str,  # Parsed content from response
    "metadata": {
        "model": str,  # Model actually used
        "latency_ms": float,  # Request latency in milliseconds
        "tokens_prompt": int,  # Tokens in prompt
        "tokens_completion": int,  # Tokens in completion
        "tokens_total": int,  # Total tokens
        "finish_reason": str,  # Why generation stopped
        "raw_response": dict  # Full API response
    }
}
```

**Raises:**
- `OpenRouterError`: All errors are wrapped in this typed exception

### OpenRouterError

Custom exception with:
- `message`: Human-readable error message
- `status_code`: HTTP status code (if available)
- `response_data`: Full error response (if available)

## Testing

Run the test script:

```bash
cd packages/api
python -m src.ai._test_openrouter
```

Or from the API directory:

```bash
python src/ai/_test_openrouter.py
```

## Configuration

The client uses configuration from `config.py`:
- `OPENROUTER_API_KEY`: Your OpenRouter API key
- `OPENROUTER_MODEL`: Default model to use

Set these in your `.env` file (see `.env.example`).

