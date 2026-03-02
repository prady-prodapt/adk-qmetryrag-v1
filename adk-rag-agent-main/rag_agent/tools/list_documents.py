"""
Tool for listing all documents in a specific Vertex AI RAG corpus.
"""

from typing import Dict, List, Union
from vertexai import rag
from google.adk.tools.tool_context import ToolContext
from .utils import check_corpus_exists, get_corpus_resource_name

def list_documents(
    corpus_name: str,
    tool_context: ToolContext,
) -> dict:
    """
    List all documents in a specific RAG corpus.

    Args:
        corpus_name (str): The name or full resource name of the corpus to list documents from.
                           If empty, the current corpus will be used.
        tool_context (ToolContext): The tool context

    Returns:
        dict: A list of documents and status
    """
    try:
        # Check if corpus exists
        if not check_corpus_exists(corpus_name, tool_context):
            return {
                "status": "error",
                "message": f"Corpus '{corpus_name}' does not exist or not specified.",
                "corpus_name": corpus_name,
            }

        # Get the corpus resource name
        corpus_resource_name = get_corpus_resource_name(corpus_name)

        # Get the list of documents
        files = rag.list_files(corpus_resource_name)

        # Process file information into a more usable format
        file_info: List[Dict[str, Union[str, int]]] = []
        for f in files:
            file_data: Dict[str, Union[str, int]] = {
                "file_id": f.name.split("/")[-1],
                "display_name": f.display_name if hasattr(f, "display_name") else "",
                "resource_name": f.name,
                "create_time": str(f.create_time) if hasattr(f, "create_time") else "",
                "source_uri": f.source_uri if hasattr(f, "source_uri") else "",
            }
            file_info.append(file_data)

        return {
            "status": "success",
            "message": f"Found {len(file_info)} documents in corpus",
            "corpus_name": corpus_name,
            "documents": file_info,
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Error listing documents: {str(e)}",
            "corpus_name": corpus_name,
            "documents": [],
        }
