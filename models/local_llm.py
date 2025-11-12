"""
Local LLM Model Wrapper for Agno Framework
Supports Hugging Face transformers models (Llama, Mistral, etc.)
"""
# Lazy imports - only load when actually needed (not in test mode)
from typing import Optional, List, Dict, Any
import logging

logger = logging.getLogger(__name__)

# These will be imported only when needed (not for mock model)
_torch = None
_AutoTokenizer = None
_AutoModelForCausalLM = None

def _lazy_import_torch():
    """Lazy import torch - only when actually needed."""
    global _torch
    if _torch is None:
        import torch
        _torch = torch
    return _torch

def _lazy_import_transformers():
    """Lazy import transformers - only when actually needed."""
    global _AutoTokenizer, _AutoModelForCausalLM
    if _AutoTokenizer is None:
        from transformers import AutoTokenizer, AutoModelForCausalLM
        _AutoTokenizer = AutoTokenizer
        _AutoModelForCausalLM = AutoModelForCausalLM
    return _AutoTokenizer, _AutoModelForCausalLM


class LocalLLMModel:
    """
    Wrapper for local Hugging Face models to work with Agno framework.
    Supports Llama 3.1 8B Instruct and other chat models.
    """
    
    def __init__(
        self,
        model_name: str = "meta-llama/Llama-3.1-8B-Instruct",
        device: Optional[str] = None,
        load_in_8bit: bool = False,
        load_in_4bit: bool = False,
        temperature: float = 0.7,
        max_tokens: int = 2000
    ):
        """
        Initialize the local LLM model.
        
        Args:
            model_name: Hugging Face model identifier
            device: Device to load model on ('cuda', 'cpu', or None for auto)
            load_in_8bit: Use 8-bit quantization (requires bitsandbytes)
            load_in_4bit: Use 4-bit quantization (requires bitsandbytes)
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
        """
        self.model_name = model_name
        self.temperature = temperature
        self.max_tokens = max_tokens
        
        # Lazy import torch and transformers
        torch = _lazy_import_torch()
        AutoTokenizer, AutoModelForCausalLM = _lazy_import_transformers()
        
        # Determine device
        if device is None:
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device
        
        logger.info(f"Loading model {model_name} on device: {self.device}")
        
        # Load tokenizer
        logger.info("Loading tokenizer...")
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        
        # Set pad token if not set
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        
        # Load model with optional quantization
        logger.info("Loading model (this may take a while)...")
        model_kwargs = {
            "torch_dtype": torch.float16 if self.device == "cuda" else torch.float32,
            "device_map": "auto" if self.device == "cuda" else None,
        }
        
        if load_in_8bit or load_in_4bit:
            try:
                from transformers import BitsAndBytesConfig
                quantization_config = BitsAndBytesConfig(
                    load_in_8bit=load_in_8bit,
                    load_in_4bit=load_in_4bit
                )
                model_kwargs["quantization_config"] = quantization_config
            except ImportError:
                logger.warning("bitsandbytes not available, loading full precision model")
        
        self.model = AutoModelForCausalLM.from_pretrained(
            model_name,
            **model_kwargs
        )
        
        if self.device == "cpu":
            self.model = self.model.to(self.device)
        
        logger.info(f"Model loaded successfully on {self.device}")
    
    def generate(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_new_tokens: Optional[int] = None
    ) -> str:
        """
        Generate a response from the model.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Override default temperature
            max_new_tokens: Override default max tokens
            
        Returns:
            Generated text response
        """
        temp = temperature if temperature is not None else self.temperature
        max_tokens = max_new_tokens if max_new_tokens is not None else self.max_tokens
        
        # Format messages for chat template
        try:
            # Apply chat template
            inputs = self.tokenizer.apply_chat_template(
                messages,
                add_generation_prompt=True,
                tokenize=True,
                return_dict=True,
                return_tensors="pt",
            ).to(self.device)
        except Exception as e:
            # Fallback: simple prompt formatting
            logger.warning(f"Chat template failed, using simple format: {e}")
            prompt = "\n".join([f"{msg['role']}: {msg['content']}" for msg in messages])
            prompt += "\nassistant: "
            inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)
        
        # Generate
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=max_tokens,
                temperature=temp,
                do_sample=temp > 0,
                pad_token_id=self.tokenizer.pad_token_id,
                eos_token_id=self.tokenizer.eos_token_id,
            )
        
        # Decode response
        if isinstance(inputs, dict) and "input_ids" in inputs:
            input_length = inputs["input_ids"].shape[-1]
        else:
            input_length = inputs.shape[-1]
        
        response = self.tokenizer.decode(
            outputs[0][input_length:],
            skip_special_tokens=True
        )
        
        return response.strip()
    
    def __call__(self, prompt: str, **kwargs) -> str:
        """
        Call the model with a simple prompt string.
        
        Args:
            prompt: Input prompt text
            **kwargs: Additional generation parameters
            
        Returns:
            Generated text
        """
        messages = [{"role": "user", "content": prompt}]
        return self.generate(messages, **kwargs)


class AgnoLocalLLM:
    """
    Agno-compatible wrapper for local LLM models.
    This class mimics the interface of Agno's model classes.
    """
    
    def __init__(
        self,
        model_name: str = "meta-llama/Llama-3.1-8B-Instruct",
        id: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        device: Optional[str] = None,
        load_in_8bit: bool = False,
        load_in_4bit: bool = False
    ):
        """
        Initialize Agno-compatible local LLM.
        
        Args:
            model_name: Hugging Face model identifier
            id: Model ID (for compatibility, uses model_name if not provided)
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            device: Device to use ('cuda', 'cpu', or None for auto)
            load_in_8bit: Use 8-bit quantization
            load_in_4bit: Use 4-bit quantization
        """
        self.id = id or model_name
        self.model = LocalLLMModel(
            model_name=model_name,
            device=device,
            load_in_8bit=load_in_8bit,
            load_in_4bit=load_in_4bit,
            temperature=temperature,
            max_tokens=max_tokens
        )
        self.temperature = temperature
    
    def generate(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """Generate response from messages."""
        return self.model.generate(messages, **kwargs)
    
    def __call__(self, prompt: str, **kwargs) -> str:
        """Call model with prompt."""
        return self.model(prompt, **kwargs)


# Mock model for testing (no download required)
# Try to make it compatible with Agno by checking if we can inherit from Model
# NOTE: This is imported BEFORE torch, so test mode doesn't require torch at all
try:
    from agno.models.base import Model as AgnoModel
    from agno.models.response import ModelResponse
    _AGNO_MODEL_AVAILABLE = True
except ImportError:
    _AGNO_MODEL_AVAILABLE = False
    AgnoModel = object
    ModelResponse = None

class MockLocalLLM(AgnoModel if _AGNO_MODEL_AVAILABLE else object):
    """
    Mock LLM model for testing - no download or heavy dependencies needed.
    Returns simple responses for testing purposes.
    Compatible with Agno framework interface.
    """
    
    def __init__(self, temperature: float = 0.7, max_tokens: int = 2000):
        if _AGNO_MODEL_AVAILABLE:
            super().__init__(id="test-mock-model")
        self.id = "test-mock-model"
        self.temperature = temperature
        self.max_tokens = max_tokens
        # Create inner mock model
        self._mock_model = MockModelCore()
        # Create a model attribute that Agno expects (similar to AgnoLocalLLM structure)
        self.model = self._mock_model
        logger.info("Mock model initialized (test mode)")
    
    def generate(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """Generate response - delegates to mock model."""
        return self._mock_model.generate(messages, **kwargs)
    
    def __call__(self, prompt: str, **kwargs) -> str:
        """Call model with prompt."""
        return self.generate([{"role": "user", "content": prompt}], **kwargs)
    
    # Required Agno Model abstract methods
    def invoke(self, messages, **kwargs):
        """Invoke the model (Agno interface)."""
        # Agno expects a ModelResponse object
        response_text = self.generate(messages, **kwargs)
        if _AGNO_MODEL_AVAILABLE and ModelResponse:
            return ModelResponse(content=response_text, role="assistant")
        else:
            # Fallback if ModelResponse not available
            class SimpleResponse:
                def __init__(self, content):
                    self.content = content
                    self.role = "assistant"
                    self.tool_calls = []
            return SimpleResponse(response_text)
    
    async def ainvoke(self, messages, **kwargs):
        """Async invoke (Agno interface)."""
        import asyncio
        return self.generate(messages, **kwargs)
    
    def invoke_stream(self, messages, **kwargs):
        """Stream invoke (Agno interface)."""
        response = self.generate(messages, **kwargs)
        # Yield response as chunks
        words = response.split()
        for word in words:
            yield word + " "
    
    async def ainvoke_stream(self, messages, **kwargs):
        """Async stream invoke (Agno interface)."""
        response = self.generate(messages, **kwargs)
        words = response.split()
        for word in words:
            yield word + " "
    
    def _parse_provider_response(self, response, **kwargs):
        """Parse provider response (Agno interface)."""
        return response
    
    def _parse_provider_response_delta(self, delta, **kwargs):
        """Parse provider response delta (Agno interface)."""
        return delta


class MockModelCore:
    """Core mock model that generates responses."""
    
    def generate(self, messages, **kwargs) -> str:
        """Generate a simple mock response."""
        # Handle both dict and Message objects (from Agno)
        if messages:
            last_msg = messages[-1]
            # Check if it's a Message object (has content attribute) or dict
            if hasattr(last_msg, 'content'):
                user_message = last_msg.content
            elif isinstance(last_msg, dict):
                user_message = last_msg.get('content', '')
            else:
                user_message = str(last_msg)
        else:
            user_message = ''
        
        # Simple rule-based responses for testing
        user_lower = user_message.lower() if isinstance(user_message, str) else ''
        if 'financial' in user_lower or 'analysis' in user_lower:
            return "Based on the financial data provided, I've identified key trends and metrics. The analysis shows positive growth indicators with some areas requiring attention."
        elif 'risk' in user_lower:
            return "Risk assessment indicates moderate risk levels. Key risk factors include market volatility and operational dependencies. Recommendations: diversify portfolio and strengthen risk management protocols."
        elif 'strategy' in user_lower:
            return "Strategic recommendations: 1) Focus on high-growth markets, 2) Optimize operational efficiency, 3) Strengthen competitive positioning through innovation."
        else:
            msg_preview = str(user_message)[:50] if user_message else ''
            return f"Mock response to: {msg_preview}... This is a test mode response. The system is working correctly."


# Convenience function to create model instance
def create_local_llm(
    model_name: str = "meta-llama/Llama-3.1-8B-Instruct",
    temperature: float = 0.7,
    max_tokens: int = 2000,
    device: Optional[str] = None
) -> AgnoLocalLLM:
    """
    Create a local LLM model instance.
    
    Args:
        model_name: Hugging Face model identifier
        temperature: Sampling temperature
        max_tokens: Maximum tokens to generate
        device: Device to use
        
    Returns:
        AgnoLocalLLM instance
    """
    return AgnoLocalLLM(
        model_name=model_name,
        temperature=temperature,
        max_tokens=max_tokens,
        device=device
    )



