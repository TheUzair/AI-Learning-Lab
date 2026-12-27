import os
import sys

from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_groq import ChatGroq
from langchain_pinecone import PineconeEmbeddings, PineconeVectorStore
from pinecone import Pinecone, PineconeException

EMBEDDING_MODEL = "llama-text-embed-v2"
DEFAULT_NAMESPACE_KEY = "__default__"
MIN_SIMILARITY_SCORE = 0.20
NO_ANSWER_MESSAGE = "I don't know based on the provided document."


def get_env_var(name: str) -> str:
    value = os.getenv(name)
    if not value:
        print(f"Error: Missing required environment variable '{name}' in .env")
        sys.exit(1)
    return value


def normalize_namespace(namespace: str | None) -> str:
    """Map Pinecone's '__default__' label to the empty string LangChain expects."""
    if not namespace or namespace == DEFAULT_NAMESPACE_KEY:
        return ""
    return namespace


def list_namespaces(pc: Pinecone, index_name: str) -> dict[str, int]:
    """Return a mapping of namespace name -> vector count for an index."""
    if not pc.has_index(index_name):
        return {}
    stats = pc.Index(index_name).describe_index_stats()
    return {
        ns: int(info["vector_count"])
        for ns, info in (stats.namespaces or {}).items()
    }


def verify_index_ready(pc: Pinecone, index_name: str) -> None:
    if not pc.has_index(index_name):
        print(f"Index '{index_name}' not found. Run uv run ingest.py first.")
        sys.exit(1)

    stats = pc.Index(index_name).describe_index_stats()
    if stats.total_vector_count == 0:
        print(f"Index '{index_name}' is empty. Run uv run ingest.py first.")
        sys.exit(1)

    print(f"Connected to '{index_name}' ({stats.total_vector_count} vectors).")


def get_vector_store(index_name: str) -> PineconeVectorStore:
    embeddings = PineconeEmbeddings(model=EMBEDDING_MODEL)
    return PineconeVectorStore(index_name=index_name, embedding=embeddings)


def retrieve_chunks(
    vector_store: PineconeVectorStore,
    question: str,
    k: int = 5,
    namespace: str | None = None,
) -> list[tuple[Document, float]]:
    return vector_store.similarity_search_with_score(
        question,
        k=k,
        namespace=normalize_namespace(namespace),
    )


def build_prompt(results: list[tuple[Document, float]], question: str) -> str:
    context_blocks = []
    for doc, score in results:
        page = int(doc.metadata.get("page", 0))
        source = doc.metadata.get("source", "Unknown")
        context_blocks.append(
            f"[Page {page} | {source} | score: {score:.3f}]\n{doc.page_content}"
        )

    context = "\n\n---\n\n".join(context_blocks)

    prompt = f"""You are a helpful assistant answering questions about a PDF document.
Answer the question using ONLY the context provided below.
Cite the source page numbers in your answer like [Page X].
If the answer is not present in the context, say "{NO_ANSWER_MESSAGE}"

Context:
{context}

Question: {question}

Answer:"""

    return prompt


def generate_answer(prompt: str, model_name: str) -> str:
    llm = ChatGroq(model=model_name, temperature=0)
    response = llm.invoke(prompt)
    return str(response.content)


def answer_question(
    vector_store: PineconeVectorStore,
    question: str,
    model_name: str,
    k: int = 5,
    namespace: str | None = None,
    min_score: float = MIN_SIMILARITY_SCORE,
) -> tuple[str, list[tuple[Document, float]], bool]:
    """Run retrieval + score gate + LLM generation.

    Returns (answer, results, llm_called). Skips the LLM call when no chunk
    meets min_score so we save tokens and avoid hallucinations.
    """
    results = retrieve_chunks(
        vector_store, question=question, k=k, namespace=namespace
    )
    if not results or results[0][1] < min_score:
        return NO_ANSWER_MESSAGE, results, False

    prompt = build_prompt(results, question=question)
    answer = generate_answer(prompt, model_name)
    return answer, results, True


def main() -> None:
    # 1. Load and validate required environment variables (LangSmith is optional)
    load_dotenv()
    api_key = get_env_var("PINECONE_API_KEY")
    index_name = get_env_var("PINECONE_INDEX_NAME")
    model_name = get_env_var("GROQ_MODEL")
    get_env_var("GROQ_API_KEY")

    try:
        # 2. Verify existing Pinecone index and pick a namespace
        pc = Pinecone(api_key=api_key)
        verify_index_ready(pc, index_name)
        namespaces = list_namespaces(pc, index_name)
        ns_keys = sorted(namespaces.keys())

        selected_ns = ns_keys[0]
        if len(ns_keys) > 1:
            print("\nAvailable PDF namespaces:")
            for idx, ns in enumerate(ns_keys, start=1):
                print(f"  {idx}. {ns} ({namespaces[ns]} vectors)")
            choice = input(f"Choose [1-{len(ns_keys)}] (default 1): ").strip()
            if choice.isdigit() and 1 <= int(choice) <= len(ns_keys):
                selected_ns = ns_keys[int(choice) - 1]

        print(f"Querying namespace: '{selected_ns}'")
        vector_store = get_vector_store(index_name)

        # 3. Interactive Q&A loop
        while True:
            question = input("\nAsk a question (or 'exit'): ").strip()
            if not question or question.lower() in {"exit", "quit"}:
                print("Goodbye!")
                break

            # 4. Retrieve, check similarity threshold, and generate answer
            answer, results, llm_called = answer_question(
                vector_store=vector_store,
                question=question,
                model_name=model_name,
                k=5,
                namespace=selected_ns,
            )

            if not llm_called:
                print(
                    f"\n(Skipped LLM call — top score below {MIN_SIMILARITY_SCORE:.2f})"
                )

            print(f"\nAnswer:\n{answer}")
            print("\nSources:")
            for doc, score in results:
                page = int(doc.metadata.get("page", 0))
                source = doc.metadata.get("source", "Unknown")
                print(f"  - Page {page} ({source}, score: {score:.3f})")

    except PineconeException as exc:
        print(f"Pinecone error: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()

