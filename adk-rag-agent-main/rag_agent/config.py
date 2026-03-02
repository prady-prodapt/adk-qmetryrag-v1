"""
Configuration settings for the RAG Agent.

These settings are used by the various RAG tools.
Vertex AI initialization is performed in the package's __init__.py
"""

import os

from dotenv import load_dotenv

# Load environment variables (this is redundant if __init__.py is imported first,
# but included for safety when importing config directly)
load_dotenv()

# Authentication settings (use gcloud ADC only)
CREDENTIALS_PATH = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")

# Vertex AI settings
PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT")
LOCATION = os.environ.get("GOOGLE_CLOUD_LOCATION")

# RAG settings
DEFAULT_CHUNK_SIZE = 512
DEFAULT_CHUNK_OVERLAP = 100
DEFAULT_TOP_K = 3
DEFAULT_DISTANCE_THRESHOLD = 0.5
DEFAULT_EMBEDDING_MODEL = "publishers/google/models/text-embedding-005"
DEFAULT_EMBEDDING_REQUESTS_PER_MIN = 1000

# LLM Gateway settings
LLM_GATEWAY_URL = os.environ.get(
    "LLM_GATEWAY_URL",
    "https://llmgateway-qa.sysco.com/dim-apic-llm-proxy-service-v1/chat/completions",
)
LLM_GATEWAY_AUTH_TOKEN = os.environ.get("LLM_GATEWAY_AUTH_TOKEN", "WFovrddvWWZkW230jXFx1PsG5eWG")
LLM_GATEWAY_MODEL = os.environ.get("LLM_GATEWAY_MODEL", "google/gemini-2.5-flash")
LLM_GATEWAY_CORRELATION_ID = os.environ.get(
    "LLM_GATEWAY_CORRELATION_ID",
    "ad8fb4a5-ec5a-4938-a26c-b0498216b012",
)
LLM_GATEWAY_REQUEST_ID = os.environ.get("LLM_GATEWAY_REQUEST_ID", "")
