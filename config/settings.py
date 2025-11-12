"""
Configuration settings for the Financial Multi-Agent System.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Project root directory
PROJECT_ROOT = Path(__file__).parent.parent

# Data directories
DATA_DIR = PROJECT_ROOT / "data"
REPORTS_DIR = PROJECT_ROOT / "reports"
OUTPUT_DIR = PROJECT_ROOT / "output"

# Create directories if they don't exist
DATA_DIR.mkdir(exist_ok=True)
REPORTS_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

# Model Configuration (Local Open Source Model)
# Use "test" for mock mode (no download needed) - recommended for testing
# Or use: TinyLlama/TinyLlama-1.1B-Chat-v1.0 (~600MB) for real model
LOCAL_MODEL_NAME = os.getenv("LOCAL_MODEL_NAME", "test")
MODEL_DEVICE = os.getenv("MODEL_DEVICE", None)  # None = auto-detect (cuda/cpu)
LOAD_IN_8BIT = os.getenv("LOAD_IN_8BIT", "false").lower() == "true"
LOAD_IN_4BIT = os.getenv("LOAD_IN_4BIT", "false").lower() == "true"

# Agent Configuration
AGENT_TEMPERATURE = float(os.getenv("AGENT_TEMPERATURE", "0.7"))
AGENT_MAX_TOKENS = int(os.getenv("AGENT_MAX_TOKENS", "2000"))

# Supported file formats
SUPPORTED_FORMATS = [".csv", ".xlsx", ".xls", ".pdf", ".docx"]

# Report Configuration
REPORT_TITLE = "Financial Analysis Report"
REPORT_AUTHOR = "Financial Multi-Agent System"
REPORT_MARGIN = 50

# Financial Metrics Configuration
METRICS_TO_CALCULATE = [
    "revenue_growth",
    "profit_margin",
    "debt_to_equity",
    "current_ratio",
    "quick_ratio",
    "return_on_equity",
    "return_on_assets"
]


