import os
import tempfile
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from pinecone import Pinecone, PineconeException

from ingest import (
    ensure_index_exists,
    index_chunks,
    load_doc,
    make_namespace,
    split_docs,
)
from query import (
    DEFAULT_NAMESPACE_KEY,
    MIN_SIMILARITY_SCORE,
    answer_question,
    get_vector_store,
    list_namespaces,
    normalize_namespace,
)

load_dotenv()

REQUIRED_ENV_VARS = (
    "PINECONE_API_KEY",
    "PINECONE_INDEX_NAME",
    "GROQ_API_KEY",
    "GROQ_MODEL",
)


@st.cache_resource
def get_pinecone_client(api_key: str) -> Pinecone:
    return Pinecone(api_key=api_key)


@st.cache_resource
def get_cached_vector_store(index_name: str):
    return get_vector_store(index_name)


def format_namespace(ns: str, vector_count: int) -> str:
    label = "default (existing eBook)" if ns == DEFAULT_NAMESPACE_KEY else ns
    return f"{label} ({vector_count} chunks)"


def render_sources(sources: list[dict]) -> None:
    if not sources:
        return
    with st.expander(f"Sources ({len(sources)} chunks)"):
        for src in sources:
            st.markdown(
                f"**Page {src['page']}** · `{src['source']}` · "
                f"score: `{src['score']:.3f}`"
            )
            st.caption(src["snippet"])


@st.dialog("Confirm Delete", dismissible=True)
def confirm_delete_dialog(
    pc: Pinecone, index_name: str, namespace: str
) -> None:
    label = "default (existing eBook)" if namespace == DEFAULT_NAMESPACE_KEY else namespace
    st.warning(
        f"Are you sure you want to permanently delete **`{label}`** and all of its indexed chunks? "
        "This action cannot be undone."
    )
    col_cancel, col_confirm = st.columns(2)
    with col_cancel:
        if st.button("Cancel"):
            st.rerun()
    with col_confirm:
        if st.button("Confirm Delete", type="primary"):
            try:
                pc.Index(index_name).delete(
                    delete_all=True,
                    namespace=normalize_namespace(namespace),
                )
                st.session_state.messages_by_ns.pop(namespace, None)
                st.session_state.pop("selected_ns", None)
                st.toast(f"Deleted '{label}' and its data.")
                st.rerun()
            except PineconeException as exc:
                st.error(f"Failed to delete PDF data: {exc}")


def main() -> None:
    st.set_page_config(page_title="RAG PDF Q&A", page_icon="📄", layout="wide")
    st.title("📄 RAG PDF Q&A")
    st.caption(
        "Upload a PDF, index it into Pinecone (isolated by namespace), and ask grounded questions powered by Groq."
    )

    missing = [var for var in REQUIRED_ENV_VARS if not os.getenv(var)]
    if missing:
        st.error(f"Missing required environment variables: {', '.join(missing)}")
        st.stop()

    api_key = os.environ["PINECONE_API_KEY"]
    index_name = os.environ["PINECONE_INDEX_NAME"]
    model_name = os.environ["GROQ_MODEL"]

    try:
        pc = get_pinecone_client(api_key)
        namespaces = list_namespaces(pc, index_name)
    except PineconeException as exc:
        st.error(f"Could not connect to Pinecone: {exc}")
        st.stop()

    if "messages_by_ns" not in st.session_state:
        st.session_state.messages_by_ns = {}

    with st.sidebar:
        st.header("1. Upload & Index PDF")
        uploaded_file = st.file_uploader("Choose a PDF file", type=["pdf"])
        if st.button("Index PDF", type="primary", disabled=uploaded_file is None):
            tmp_path: Path | None = None
            try:
                with st.spinner(f"Indexing '{uploaded_file.name}'..."):
                    with tempfile.NamedTemporaryFile(
                        delete=False, suffix=".pdf"
                    ) as tmp_file:
                        tmp_file.write(uploaded_file.getvalue())
                        tmp_path = Path(tmp_file.name)

                    ensure_index_exists(pc, index_name)
                    docs = load_doc(tmp_path, source_name=uploaded_file.name)
                    chunks = split_docs(docs)
                    namespace = make_namespace(uploaded_file.name)
                    index_chunks(chunks, index_name, namespace=namespace)

                st.session_state.selected_ns = namespace
                st.success(
                    f"Indexed {len(chunks)} chunks into namespace '{namespace}'!"
                )
                st.rerun()
            except (PineconeException, FileNotFoundError, ValueError) as exc:
                st.error(f"Failed to index PDF: {exc}")
            finally:
                if tmp_path and tmp_path.exists():
                    tmp_path.unlink()

        st.divider()
        st.header("2. Select Document")
        ns_options = sorted(namespaces.keys())
        if not ns_options:
            st.info("No PDFs indexed yet. Upload one above to get started.")
            selected_ns = None
        else:
            default_idx = 0
            if st.session_state.get("selected_ns") in ns_options:
                default_idx = ns_options.index(st.session_state.selected_ns)

            selected_ns = st.selectbox(
                "Active namespace",
                options=ns_options,
                index=default_idx,
                format_func=lambda ns: format_namespace(ns, namespaces[ns]),
            )
            st.session_state.selected_ns = selected_ns

        st.divider()
        st.header("Retrieval Settings")
        top_k = st.slider("Top-K chunks", min_value=1, max_value=10, value=5)
        min_score = st.slider(
            "Min similarity score",
            min_value=0.0,
            max_value=0.8,
            value=MIN_SIMILARITY_SCORE,
            step=0.05,
            help="Skips the LLM call if the best matching chunk scores below this value.",
        )

        if selected_ns and st.button("Clear chat for this PDF"):
            st.session_state.messages_by_ns[selected_ns] = []
            st.rerun()
        
        if selected_ns:
            st.divider()
            st.header("Danger Zone")
            if st.button("Delete PDF and its data"):
                confirm_delete_dialog(pc, index_name, selected_ns)
            

    if not selected_ns:
        st.info("👈 Upload and index a PDF in the sidebar to start asking questions.")
        return

    history = st.session_state.messages_by_ns.setdefault(selected_ns, [])
    for msg in history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg["role"] == "assistant":
                if msg.get("skipped_llm"):
                    st.caption("⚡ Skipped LLM call (top chunk score below threshold).")
                render_sources(msg.get("sources", []))

    question = st.chat_input("Ask a question about the selected PDF...")
    if question:
        history.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            try:
                with st.spinner("Searching document and generating answer..."):
                    vector_store = get_cached_vector_store(index_name)
                    answer, results, llm_called = answer_question(
                        vector_store=vector_store,
                        question=question,
                        model_name=model_name,
                        k=top_k,
                        namespace=selected_ns,
                        min_score=min_score,
                    )
            except Exception as exc:
                st.error(f"Error answering question: {exc}")
                return

            st.markdown(answer)
            if not llm_called:
                st.caption(
                    f"⚡ Skipped LLM call (top chunk score below {min_score:.2f})."
                )

            sources = [
                {
                    "page": int(doc.metadata.get("page", 0)),
                    "source": doc.metadata.get("source", "Unknown"),
                    "score": float(score),
                    "snippet": doc.page_content[:300].strip() + "...",
                }
                for doc, score in results
            ]
            render_sources(sources)

        history.append(
            {
                "role": "assistant",
                "content": answer,
                "sources": sources,
                "skipped_llm": not llm_called,
            }
        )


if __name__ == "__main__":
    main()
