import argparse
import os
import textwrap

from google.genai import types

from rag_agent.gateway import call_llm_gateway
from rag_agent.tools.create_corpus import create_corpus
from rag_agent.tools.rag_query import rag_query


class ToolContextStub:
    def __init__(self) -> None:
        self.state = {}


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a RAG query with optional corpus creation.")
    parser.add_argument("--corpus", default=os.environ.get("RAG_CORPUS_NAME", "qmetryRagCorpus"))
    parser.add_argument(
        "--query",
        default=os.environ.get(
            "RAG_QUERY",
            "Generate new API test cases for discount calculation failures",
        ),
    )
    parser.add_argument(
        "--create-if-missing",
        action="store_true",
        default=True,
        help="Create the corpus if it does not exist.",
    )
    args = parser.parse_args()

    corpus = args.corpus
    query = args.query
    tool_context = ToolContextStub()

    result = rag_query(corpus, query, tool_context)
    print("RAG_QUERY_RESULT:", result)

    if result.get("status") != "success":
        message = result.get("message", "")
        if args.create_if_missing and "does not exist" in message:
            print(f"Corpus '{corpus}' missing. Creating it now...")
            create_result = create_corpus(corpus, tool_context)
            print("CREATE_CORPUS_RESULT:", create_result)
            if create_result.get("status") != "success":
                return
            result = rag_query(corpus, query, tool_context)
            print("RAG_QUERY_RESULT:", result)
            if result.get("status") != "success":
                return
        else:
            return

    cases = "\n\n".join([entry.get("text", "") for entry in result.get("results", [])])
    template = textwrap.dedent(
        """
        You are a QA reasoning assistant.
        Analyze retrieved historical test cases and identify gaps.
        Then produce a refined prompt to generate new FUNCTIONAL API test cases.

        User Intent:
        {query}

        Retrieved Test Cases:
        {cases}

        Return JSON with:
        - covered_scenarios
        - missing_scenarios
        - generation_prompt
        """
    ).strip()
    prompt = template.format(query=query, cases=cases)

    message = types.Content(role="user", parts=[types.Part(text=prompt)])
    response = call_llm_gateway([message])
    print("LLM_RESPONSE:", response)


if __name__ == "__main__":
    main()
