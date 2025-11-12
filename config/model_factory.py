"""
Model factory to create the appropriate model based on configuration.
Uses only open-source local models via Hugging Face Transformers.
"""
from config.settings import (
    LOCAL_MODEL_NAME,
    MODEL_DEVICE,
    LOAD_IN_8BIT,
    LOAD_IN_4BIT,
    AGENT_TEMPERATURE,
    AGENT_MAX_TOKENS,
)
import logging

logger = logging.getLogger(__name__)


def get_model():
    """
    Get the local open-source model based on configuration.
    
    Returns:
        AgnoLocalLLM model instance
    """
    # Test mode - uses a simple mock model (no download needed)
    if LOCAL_MODEL_NAME.lower() == "test":
        logger.info("Using test/mock model (no download required)")
        from models.local_llm import MockLocalLLM
        return MockLocalLLM(
            temperature=AGENT_TEMPERATURE,
            max_tokens=AGENT_MAX_TOKENS
        )
    
    logger.info(f"Using local open-source model: {LOCAL_MODEL_NAME}")
    from models.local_llm import AgnoLocalLLM
    
    return AgnoLocalLLM(
        model_name=LOCAL_MODEL_NAME,
        temperature=AGENT_TEMPERATURE,
        max_tokens=AGENT_MAX_TOKENS,
        device=MODEL_DEVICE,
        load_in_8bit=LOAD_IN_8BIT,
        load_in_4bit=LOAD_IN_4BIT
    )



