"""
AI Orchestrator Service
Routes AI tasks to appropriate providers:
- OpenRouter → Text-based tasks (analysis, reasoning, summarization)
- Gemini → Multimodal triage (text + images, complex reasoning)
"""
import os
import json
import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime

# Try to import OpenAI (for OpenRouter compatibility)
try:
    from openai import AsyncOpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    AsyncOpenAI = None

from services.gemini_service import GeminiService

class AIOrchestratorService:
    def __init__(self):
        self.openrouter_api_key = os.getenv("OPENROUTER_API_KEY", "")
        self.openrouter_model = os.getenv("OPENROUTER_MODEL", "anthropic/claude-3.5-sonnet")
        self.use_mock_openrouter = os.getenv("USE_MOCK_OPENROUTER", "true").lower() == "true"
        
        # Initialize Gemini service
        self.gemini_service = GeminiService()
        
        # Initialize OpenRouter client if available
        if not self.use_mock_openrouter and OPENAI_AVAILABLE and self.openrouter_api_key:
            try:
                self.openrouter_client = AsyncOpenAI(
                    api_key=self.openrouter_api_key,
                    base_url="https://openrouter.ai/api/v1"
                )
            except Exception as e:
                print(f"OpenRouter initialization error, using mock: {e}")
                self.use_mock_openrouter = True
                self.openrouter_client = None
        else:
            self.use_mock_openrouter = True
            self.openrouter_client = None
    
    async def route_task(
        self,
        task_type: str,
        input_data: Dict[str, Any],
        options: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Route task to appropriate AI provider
        
        Args:
            task_type: "text_analysis", "multimodal_triage", "reasoning", "summarization"
            input_data: Task-specific input data
            options: Optional configuration (provider preference, etc.)
        
        Returns:
            Dict with result and metadata
        """
        options = options or {}
        
        # Determine provider based on task type and input
        has_images = bool(input_data.get("images") or input_data.get("image_data"))
        
        # Multimodal tasks → Gemini
        if task_type == "multimodal_triage" or has_images:
            return await self.multimodal_triage(
                signals=input_data.get("signals", []),
                images=input_data.get("images") or input_data.get("image_data"),
                context=input_data.get("context")
            )
        
        # Text-only tasks → OpenRouter (if available) or Gemini
        if task_type in ["text_analysis", "reasoning", "summarization"]:
            # Prefer OpenRouter for text tasks if available
            if not self.use_mock_openrouter and self.openrouter_client:
                return await self.text_analysis(
                    prompt=input_data.get("prompt", ""),
                    context=input_data.get("context"),
                    system_prompt=input_data.get("system_prompt")
                )
            else:
                # Fallback to Gemini for text tasks
                return await self._text_analysis_gemini(
                    prompt=input_data.get("prompt", ""),
                    context=input_data.get("context")
                )
        
        # Default: use Gemini
        return await self._text_analysis_gemini(
            prompt=input_data.get("prompt", ""),
            context=input_data.get("context")
        )
    
    async def text_analysis(
        self,
        prompt: str,
        context: Optional[Dict[str, Any]] = None,
        system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """Use OpenRouter for text tasks"""
        if self.use_mock_openrouter or not self.openrouter_client:
            return self._mock_text_analysis(prompt, context)
        
        try:
            start_time = datetime.utcnow()
            
            # Build messages
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            
            if context:
                context_str = json.dumps(context, indent=2)
                messages.append({
                    "role": "user",
                    "content": f"Context:\n{context_str}\n\nTask:\n{prompt}"
                })
            else:
                messages.append({"role": "user", "content": prompt})
            
            # Call OpenRouter
            response = await self.openrouter_client.chat.completions.create(
                model=self.openrouter_model,
                messages=messages,
                temperature=0.3,
                max_tokens=4096
            )
            
            processing_time = (datetime.utcnow() - start_time).total_seconds() * 1000
            
            result_text = response.choices[0].message.content
            
            # Try to parse as JSON if possible
            try:
                result_data = json.loads(result_text)
            except json.JSONDecodeError:
                result_data = {"text": result_text}
            
            return {
                "result": result_data,
                "metadata": {
                    "provider": "openrouter",
                    "model": self.openrouter_model,
                    "processing_time_ms": processing_time,
                    "cost_estimate": self._estimate_cost(response.usage.total_tokens if hasattr(response, 'usage') else 0)
                }
            }
        except Exception as e:
            print(f"OpenRouter error, falling back to Gemini: {e}")
            return await self._text_analysis_gemini(prompt, context)
    
    async def multimodal_triage(
        self,
        signals: List[Dict[str, Any]],
        images: Optional[List[bytes]] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Use Gemini for multimodal triage"""
        # Use existing Gemini service for multimodal tasks
        # This would integrate with the triage agent
        if self.gemini_service.use_mock:
            return self._mock_multimodal_triage(signals, images, context)
        
        # For now, delegate to Gemini service's existing methods
        # In a full implementation, this would handle image processing
        try:
            # Build prompt from signals
            signals_text = json.dumps(signals, indent=2)
            prompt = f"Analyze these signals for triage:\n{signals_text}"
            
            if context:
                context_text = json.dumps(context, indent=2)
                prompt += f"\n\nContext:\n{context_text}"
            
            # Use Gemini for analysis
            # Note: Full multimodal support would require image handling
            result = await self._text_analysis_gemini(prompt, context)
            
            return {
                "result": result.get("result", {}),
                "metadata": {
                    "provider": "gemini",
                    "model": self.gemini_service.model_name,
                    "processing_time_ms": result.get("metadata", {}).get("processing_time_ms", 0),
                    "multimodal": images is not None and len(images) > 0
                }
            }
        except Exception as e:
            print(f"Gemini multimodal error: {e}")
            return self._mock_multimodal_triage(signals, images, context)
    
    async def _text_analysis_gemini(
        self,
        prompt: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Fallback to Gemini for text analysis"""
        if self.gemini_service.use_mock:
            return self._mock_text_analysis(prompt, context)
        
        try:
            start_time = datetime.utcnow()
            
            # Build full prompt
            full_prompt = prompt
            if context:
                context_str = json.dumps(context, indent=2)
                full_prompt = f"Context:\n{context_str}\n\nTask:\n{prompt}"
            
            # Use Gemini's generate_content
            response = await asyncio.to_thread(
                self.gemini_service.model.generate_content,
                full_prompt,
                generation_config={
                    "temperature": 0.3,
                    "top_p": 0.95,
                    "top_k": 40,
                    "max_output_tokens": 4096,
                }
            )
            
            processing_time = (datetime.utcnow() - start_time).total_seconds() * 1000
            
            result_text = response.text
            
            # Try to parse as JSON
            try:
                result_data = json.loads(result_text)
            except json.JSONDecodeError:
                result_data = {"text": result_text}
            
            return {
                "result": result_data,
                "metadata": {
                    "provider": "gemini",
                    "model": self.gemini_service.model_name,
                    "processing_time_ms": processing_time,
                    "cost_estimate": 0.0  # Gemini pricing would go here
                }
            }
        except Exception as e:
            print(f"Gemini text analysis error: {e}")
            return self._mock_text_analysis(prompt, context)
    
    def _estimate_cost(self, tokens: int) -> float:
        """Estimate cost based on token usage (rough estimate)"""
        # Rough estimate: $0.003 per 1K tokens for Claude 3.5 Sonnet
        return (tokens / 1000) * 0.003
    
    def _mock_text_analysis(self, prompt: str, context: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Mock text analysis response"""
        return {
            "result": {
                "text": f"Mock analysis for: {prompt[:50]}...",
                "summary": "This is a mock response from the AI orchestrator",
                "confidence": 0.75
            },
            "metadata": {
                "provider": "mock",
                "model": "mock-model",
                "processing_time_ms": 100,
                "cost_estimate": 0.0
            }
        }
    
    def _mock_multimodal_triage(
        self,
        signals: List[Dict[str, Any]],
        images: Optional[List[bytes]],
        context: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Mock multimodal triage response"""
        return {
            "result": {
                "confidence": 0.8,
                "conflict_score": 0.2,
                "hypotheses": [
                    {
                        "description": "Mock hypothesis based on signals",
                        "confidence": 0.8
                    }
                ],
                "missing_evidence": []
            },
            "metadata": {
                "provider": "mock",
                "model": "mock-gemini",
                "processing_time_ms": 200,
                "multimodal": images is not None and len(images) > 0
            }
        }

