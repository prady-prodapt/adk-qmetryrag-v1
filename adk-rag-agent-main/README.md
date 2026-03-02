# Vertex AI RAG Agent with Sysco LLM Gateway

This repository contains a Google Agent Development Kit (ADK) implementation of a Retrieval Augmented Generation (RAG) agent. The system is designed to handle multi-source knowledge ingestion (GCS) and functional API test generation using a custom LLM gateway.

## 🚀 System Architecture & Code Flow

The system employs a split-responsibility architecture:
- **Knowledge Retrieval (Vertex AI)**: Handles corpus creation, document ingestion (GCS), chunking, embedding, and vector search.
- **Response Generation (Sysco LLM Gateway)**: A custom model provider intercepts generation requests via a callback to produce context-aware responses using the Sysco LLM Gateway.

```mermaid
graph TD
    User([User Query]) --> Agent[ADK RAG Agent]
    Agent --> Tool[rag_query Tool]
    Tool --> Vertex[Vertex AI RAG Corpus]
    Vertex --> Search[Vector Search]
    Search --> Context[Retrieved Context]
    Context --> Callback[Gateway Callback]
    Callback --> Gateway[Sysco LLM Gateway]
    Gateway --> Response([Final Response])
```

---

## 📂 Data Ingestion & Chunking

### 1. Ingestion Path
The agent exclusively uses **Google Cloud Storage (GCS)** for data ingestion. The primary bucket for this pipeline is `gs://sqg-rag-pipeline-demo`.

Supported document types for synthesis:
- **API Specifications**: For endpoint definitions and structures.
- **BRDs (Business Requirement Documents)**: For logic and business rules.
- **Mind-Maps / Knowledge Graphs**: For flow visualization and entity relationships.
- **XLSX / JSON / CSV**: For structured test data and mappings.

### 2. Chunking Strategy
Documents are divided into manageable pieces using Vertex AI's `TransformationConfig`:
- **Strategy**: Token-based chunking.
- **Chunk Size**: 512 tokens (default).
- **Chunk Overlap**: 100 tokens to preserve semantic context.
- **Preprocessing**: JSON files are flattened and normalized to preserve hierarchical relationships while maintaining metadata.

---

## 🛠️ Capabilities

1.  **Functional API Test Generation**: Synthesizes information from multiple sources (Specs, BRDs, etc.) to generate structured test cases (Description, Pre-conditions, Payload, Expected Response, Validation).
2.  **Query Documents**: Retrieves relevant information from the corpora.
3.  **List Corpora**: Displays available document collections.
4.  **Create Corpus**: Initializes new organized knowledge bases.
5.  **Add Data**: Ingests files from GCS paths into specific corpora.
6.  **Corpus Management**: Provides metadata, document counts, and deletion capabilities.

---

## ⚙️ Configuration & Setup

### Prerequisites
- Python 3.9+
- Google Cloud Project with Vertex AI API enabled.
- Sysco LLM Gateway credentials.

### Option 1: Using a Service Account (Recommended for environments without gcloud CLI)

If you have a service account JSON key file (e.g., `adk-rag-sqg-1b87eb5e1d64.json`), place it in the project root. The agent is configured to automatically detect and use this file for authentication.

1.  **Place the JSON file** in the root directory.
2.  **No further setup** is required for authentication; the system will extract the `PROJECT_ID` directly from the file.

### Option 2: Using Google Cloud CLI

If you prefer using the CLI or are running in a local developer environment with the CLI installed:

1.  **Install Google Cloud CLI**:
    - Visit [Google Cloud SDK](https://cloud.google.com/sdk/docs/install) for installation instructions for your OS

2.  **Initialize and Login**:
    ```bash
    gcloud init
    gcloud auth application-default login
    ```

3.  **Enable Required APIs**:
    ```bash
    gcloud services enable aiplatform.googleapis.com
    ```

### Installation
1.  **Set up Virtual Environment**:
    ```bash
    python -m venv .venv
    source .venv/bin/activate # .venv\Scripts\activate on Windows
    ```
2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

### Environment Variables (.env)
```env
GOOGLE_CLOUD_PROJECT="your-project-id"
GOOGLE_CLOUD_LOCATION="us-west1"
LLM_GATEWAY_AUTH_TOKEN="your-bearer-token"
LLM_GATEWAY_URL="https://llmgateway-qa.sysco.com/dim-apic-llm-proxy-service-v1/chat/completions"
```

---

## 📖 Best Practices
- **Consistent Formatting**: Ensure JSON/CSV files are well-structured before ingestion.
- **GCS Prioritization**: Always upload source documents to GCS before importing to the RAG corpus.
- **Multi-Source Context**: Ask the agent specifically to reference different document types (e.g., "Based on the BRD and the API Spec...") for higher-quality test cases.

---

## 🔗 Additional Resources
- [Vertex AI RAG Documentation](https://cloud.google.com/vertex-ai/generative-ai/docs/rag-overview)
- [ADK Framework](https://github.com/google/agents-framework)

## Generating the LLM Access Token

To generate the LLM access token, run the provided script from the root of the project directory.

### For Windows (PowerShell)
```powershell
.\scripts\get_llm_gateway_token.ps1
```

### For Linux / macOS (Bash)
```bash
source /home/pradyothota/.venv/bin/activate
pwsh -File "$(realpath ./scripts/get_llm_gateway_token.ps1)"
```
