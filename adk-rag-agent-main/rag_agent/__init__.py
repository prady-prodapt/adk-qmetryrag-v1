"""
Vertex AI RAG Agent

A package for interacting with Google Cloud Vertex AI RAG capabilities.
"""

import os
import vertexai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get Vertex AI configuration from environment (use gcloud ADC only)
PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT")

LOCATION = os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1")

# RAG Engine has capacity restrictions in some regions.
# Override if a restricted region is set, unless explicitly allowed.
RESTRICTED_REGIONS = ["us-central1", "us-east1", "us-east4"]
if LOCATION in RESTRICTED_REGIONS and not os.environ.get("ALLOW_RESTRICTED_RAG_REGIONS"):
    print(f"WARNING: Region '{LOCATION}' has RAG Engine capacity limitations.")
    LOCATION = "us-west1"
    print(f"Switching to '{LOCATION}' to avoid issues. Set ALLOW_RESTRICTED_RAG_REGIONS=true to override.")

os.environ["GOOGLE_CLOUD_LOCATION"] = LOCATION

# Initialize Vertex AI at package load time
try:
    if PROJECT_ID and LOCATION:
        print(f"Initializing Vertex AI with project={PROJECT_ID}, location={LOCATION}")
        vertexai.init(project=PROJECT_ID, location=LOCATION)
        print("Vertex AI initialization successful")
    else:
        print(
            f"Missing Vertex AI configuration. PROJECT_ID={PROJECT_ID}, LOCATION={LOCATION}. "
            f"Tools requiring Vertex AI may not work properly."
        )
except Exception as e:
    print(f"Failed to initialize Vertex AI: {str(e)}")
    print("Please check your Google Cloud credentials and project settings.")

# Import agent after initialization is complete
from . import agent
