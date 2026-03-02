import textwrap

from google.genai import types

from rag_agent.gateway import call_llm_gateway
from rag_agent.tools.add_data import add_data
from rag_agent.tools.create_corpus import create_corpus
from rag_agent.tools.list_documents import list_documents
from rag_agent.tools.rag_query import rag_query


class ToolContextStub:
    def __init__(self) -> None:
        self.state = {}


def main() -> None:
    corpus = "qmetry-testcases"
    gcs_paths = ["gs://sqg-rag-pipeline-demo/qmetry-source"]
    query = "Generate new API test cases for discount calculation failures"

    ctx = ToolContextStub()

    print("CREATE_CORPUS:", create_corpus(corpus, ctx))
    print("ADD_DATA:", add_data(corpus, gcs_paths, ctx))
    print("LIST_DOCUMENTS:", list_documents(corpus, ctx))

    result = rag_query(corpus, query, ctx)
    print("RAG_QUERY_RESULT:", result)

    if result.get("status") != "success":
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
