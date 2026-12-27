import os
import re
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_pinecone import PineconeEmbeddings, PineconeVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pinecone import Pinecone, PineconeException, ServerlessSpec
from pypdf import PdfReader

INDEX_DIMENSION = 1024  # must match llama-text-embed-v2
INDEX_METRIC = "cosine"
EMBEDDING_MODEL = "llama-text-embed-v2"
FILE_PATH = Path("data/eBook-How-to-Build-a-Career-in-AI.pdf")


def get_env_var(name: str) -> str:
    value = os.getenv(name)
    if not value:
        print(f"Error: Missing required environment variable '{name}' in .env")
        sys.exit(1)
    return value


def make_namespace(filename: str) -> str:
    """Convert a PDF filename into a clean, URL-safe Pinecone namespace."""
    stem = Path(filename).stem.lower()
    slug = re.sub(r"[^a-z0-9]+", "-", stem).strip("-")
    return slug or "document"


def ensure_index_exists(pc: Pinecone, index_name: str) -> None:
    if not pc.has_index(index_name):
        print(f"Index '{index_name}' not found. Creating serverless index...")
        pc.create_index(
            name=index_name,
            dimension=INDEX_DIMENSION,
            metric=INDEX_METRIC,
            spec=ServerlessSpec(cloud="aws", region="us-east-1"),
        )
        # Wait until Pinecone finishes provisioning the index
        while not pc.describe_index(index_name).status["ready"]:
            print("Waiting for index to become ready...")
            time.sleep(2)
        print(f"Index '{index_name}' created and ready.")
        return

    print(f"Index '{index_name}' already exists. Skipping creation.")

    # Verify the existing index matches our embedding model configuration
    desc = pc.describe_index(index_name)
    if desc.dimension != INDEX_DIMENSION:
        print(
            f"Error: Index '{index_name}' has dimension {desc.dimension}, "
            f"expected {INDEX_DIMENSION}."
        )
        sys.exit(1)
    if desc.metric != INDEX_METRIC:
        print(
            f"Warning: Index '{index_name}' uses metric '{desc.metric}', "
            f"expected '{INDEX_METRIC}'."
        )

    stats = pc.Index(index_name).describe_index_stats()
    print(f"Current vector count: {stats.total_vector_count}")


def load_doc(doc_path: Path, source_name: str | None = None) -> list[Document]:
    """Load a PDF with pypdf and convert each non-empty page to a Document."""
    if not doc_path.exists():
        raise FileNotFoundError(f"PDF file not found at '{doc_path}'")

    display_source = source_name or str(doc_path)
    reader = PdfReader(doc_path)
    documents: list[Document] = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text()
        if text:
            documents.append(
                Document(
                    page_content=text,
                    metadata={
                        "source": display_source,
                        "page": page_number,
                    },
                )
            )

    total_chars = sum(len(doc.page_content) for doc in documents)
    print(f"Loaded {len(documents)} pages from '{display_source}' ({total_chars} characters).")
    return documents


def split_docs(docs: list[Document]) -> list[Document]:
    """Split page Documents into overlapping chunks for embedding."""
    text_splitter = RecursiveCharacterTextSplitter(
        separators=["\n\n", "\n", ".", " "],
        chunk_size=1000,
        chunk_overlap=200,
        length_function=len,
        is_separator_regex=False,
    )
    chunks = text_splitter.split_documents(docs)
    print(f"Split documents into {len(chunks)} chunks.")
    return chunks


def index_chunks(
    chunks: list[Document], index_name: str, namespace: str = ""
) -> list[str]:
    """Embed chunks and upsert them into Pinecone using deterministic IDs.

    Using deterministic IDs per namespace ensures re-ingesting the same PDF
    overwrites existing chunks instead of creating duplicates.
    """
    if not chunks:
        raise ValueError("No text chunks extracted from the PDF.")

    ns_prefix = namespace or "default"
    ids = [f"{ns_prefix}-chunk-{i}" for i in range(len(chunks))]

    embeddings = PineconeEmbeddings(model=EMBEDDING_MODEL)
    vector_store = PineconeVectorStore(
        index_name=index_name,
        embedding=embeddings,
        namespace=namespace,
    )
    vector_store.add_documents(documents=chunks, ids=ids)
    print(
        f"Indexed {len(chunks)} chunks into '{index_name}' "
        f"(namespace: '{ns_prefix}')."
    )
    return ids


def main() -> None:
    # 1. Load and validate required environment variables (LangSmith is optional)
    load_dotenv()
    api_key = get_env_var("PINECONE_API_KEY")
    index_name = get_env_var("PINECONE_INDEX_NAME")

    try:
        # 2. Connect to Pinecone and ensure the index is ready
        pc = Pinecone(api_key=api_key)
        ensure_index_exists(pc, index_name)

        # 3. Load PDF pages as LangChain Documents
        docs = load_doc(FILE_PATH)

        # 4. Split pages into overlapping chunks
        chunks = split_docs(docs)

        # 5. Embed chunks and store vectors in a PDF-specific namespace
        namespace = make_namespace(FILE_PATH.name)
        index_chunks(chunks, index_name, namespace=namespace)
    except (PineconeException, FileNotFoundError, ValueError) as exc:
        print(f"Error: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()

