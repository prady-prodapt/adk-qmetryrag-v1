import os
import json
import time

# 1. Set credentials before importing vertexai
creds_path = "adk-rag-sqg-1b87eb5e1d64.json"
if not os.path.exists(creds_path):
    print(f"Error: {creds_path} not found in root directory.")
    exit()
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = os.path.abspath(creds_path)

import vertexai
#from vertexai.preview import rag
from vertexai import rag

def setup_rag_system():
    # Configuration
    project_id = "adk-rag-sqg" # Fallback
    location = "us-west1"
    gcs_source_path = "gs://sqg-rag-pipeline-demo/qmetry-source/testcases_1770715084838.md"

    # 2. Authentication
    try:
        with open(creds_path, 'r') as f:
            creds_data = json.load(f)
            project_id = creds_data.get("project_id", project_id)
    except Exception as e:
        print(f"Warning: Could not read project_id from JSON, using default: {e}")

    print(f"--- RAG System Setup ---")
    print(f"Project: {project_id}")
    print(f"Location: {location}")
    
    vertexai.init(project=project_id, location=location)

    # 3. Select or Create Corpus
    print("\n[1/3] Checking for existing corpora...")
    corpora = list(rag.list_corpora())
    corpus = None
    corpus_display_name = ""

    if corpora:
        print("Available corpora:")
        for i, c in enumerate(corpora):
            print(f"  [{i+1}] {c.display_name}")
        
        print("\nChoose an action:")
        print("  [c] Create a new corpus")
        print("  [q] Quit")
        choice = input("Enter the number of the corpus to use, or an action: ").strip().lower()

        if choice == 'q':
            print("Exiting setup.")
            exit()
            return
        elif choice.isdigit() and 1 <= int(choice) <= len(corpora):
            corpus = corpora[int(choice) - 1]
            corpus_display_name = corpus.display_name
            print(f"INFO: Using existing corpus: {corpus_display_name}")
        elif choice != 'c':
            print("Invalid choice. Exiting.")
            return

    if not corpus:
        if not corpora:
            print("No existing corpora found. Let's create one.")
        corpus_display_name = input("Enter the display name for the new corpus: ").strip()
        if not corpus_display_name:
            print("Error: Corpus name cannot be empty.")
            return

        print(f"\n[2/3] Creating Corpus: {corpus_display_name}...")
        try:
            embedding_model_config = rag.RagEmbeddingModelConfig(
                vertex_prediction_endpoint=rag.VertexPredictionEndpoint(
                    publisher_model="publishers/google/models/text-embedding-005"
                )
            )
            
            corpus = rag.create_corpus(
                display_name=corpus_display_name,
                backend_config=rag.RagVectorDbConfig(
                    rag_embedding_model_config=embedding_model_config
                )
            )
            print(f"SUCCESS: Corpus created: {corpus.name}")
        except Exception as e:
            print(f"Error creating corpus: {e}")
            return

      # 4. Import Data
    print(f"\n[3/3] Importing Data into '{corpus_display_name}' from: {gcs_source_path}...")
    try:
        # Note the 'ing' in chunking_config
        transformation_config = rag.TransformationConfig(
            chunking_config=rag.ChunkingConfig(
                chunk_size=1024,
                chunk_overlap=200,
            )
        )

        print("Importing and processing files...")
        import_result = rag.import_files(
            corpus_name=corpus.name,
            paths=[gcs_source_path],
            transformation_config=transformation_config,
        )
        
        # Accessing counts with the 'rag' prefix used in the current SDK
        print("\n--- Import Job Finished ---")
        print(f"Imported: {getattr(import_result, 'imported_rag_files_count', 'N/A')}")
        print(f"Failed: {getattr(import_result, 'failed_rag_files_count', 'N/A')}")

    except Exception as e:
        print(f"Error importing data: {e}")

if __name__ == "__main__":
    setup_rag_system()
