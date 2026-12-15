import hashlib
import time
import streamlit as st
from utils.config import APP_TITLE, GOOGLE_API_KEY, TOP_K
from utils.document_loader import load_uploaded_document
from utils.chunker import chunk_documents
from utils.embedder import embed_chunks, embed_query
from utils.vector_store import VectorStore
from utils.rag import generate_answer


st.set_page_config(page_title=APP_TITLE, page_icon="📚", layout="wide")

# The app intentionally performs no document loading, embedding-model loading,
# FAISS initialization, or Gemini API call at startup.

def initialize_state():
    defaults = {
        "workspace": {},       # file_hash -> document/chunks/embeddings
        "vector_store": None,
        "chat_history": [],
        "last_indexed_count": 0,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def rebuild_session_index():
    all_chunks = []
    all_embeddings = []
    for item in st.session_state.workspace.values():
        all_chunks.extend(item["chunks"])
        all_embeddings.extend(item["embeddings"])

    if not all_chunks:
        st.session_state.vector_store = None
        return

    store = VectorStore()
    store.build_index(all_embeddings, all_chunks)
    st.session_state.vector_store = store


def add_uploaded_files(files):
    added, skipped, errors = [], [], []
    for uploaded in files:
        content = uploaded.getvalue()
        digest = hashlib.sha256(content).hexdigest()
        if digest in st.session_state.workspace:
            skipped.append(uploaded.name)
            continue

        try:
            pages = load_uploaded_document(uploaded.name, content)
            chunks = chunk_documents(pages)
            if not chunks:
                raise ValueError("No readable text was extracted from this file.")

            # Lazy load: the embedding model is initialized only here, after upload.
            embeddings = embed_chunks([chunk["text"] for chunk in chunks])
            st.session_state.workspace[digest] = {
                "name": uploaded.name,
                "chunks": chunks,
                "embeddings": embeddings,
                "size": len(content),
            }
            added.append(uploaded.name)
        except Exception as exc:
            errors.append(f"{uploaded.name}: {exc}")

    if added:
        rebuild_session_index()
        st.session_state.chat_history = []
    return added, skipped, errors


initialize_state()

with st.sidebar:
    st.title("📚 EduGov-AI")
    st.caption("Chat with your documents")
    if GOOGLE_API_KEY:
        st.success("Gemini API key detected")
    else:
        st.warning("Gemini API key is not configured")
    st.divider()
    st.subheader("Workspace")
    st.metric("Documents", len(st.session_state.workspace))
    total_chunks = sum(len(x["chunks"]) for x in st.session_state.workspace.values())
    st.metric("Text chunks", total_chunks)
    st.metric("Indexed vectors", st.session_state.vector_store.total_vectors() if st.session_state.vector_store else 0)
    st.caption("Files and the FAISS index are kept in this Streamlit session only. They are not saved to the project folder.")
    if st.button("Clear entire workspace", use_container_width=True, type="secondary"):
        st.session_state.workspace = {}
        st.session_state.vector_store = None
        st.session_state.chat_history = []
        st.rerun()

st.title("📚 EduGov-AI")
st.write("Upload your documents and ask questions across all of them. Answers are grounded in the documents in your current workspace.")

upload_tab, chat_tab = st.tabs(["📂 Documents", "💬 Ask questions"])

with upload_tab:
    st.subheader("Add documents to your workspace")
    st.write("Supported formats: PDF, DOCX, TXT and Markdown. You can add multiple files together.")
    selected_files = st.file_uploader(
        "Choose one or more documents",
        type=["pdf", "docx", "txt", "md", "markdown"],
        accept_multiple_files=True,
        help="Files are processed when you click Add documents. They are not written to disk.",
        key="document_uploader",
    )
    if st.button("➕ Add documents and build search index", type="primary", disabled=not selected_files):
        with st.spinner("Extracting text, creating chunks and generating embeddings. The first upload may take longer while the embedding model loads..."):
            added, skipped, errors = add_uploaded_files(selected_files)
        if added:
            st.success(f"Added and indexed {len(added)} document(s): {', '.join(added)}")
        if skipped:
            st.info(f"Already in this workspace (skipped): {', '.join(skipped)}")
        for error in errors:
            st.error(error)

    st.divider()
    st.subheader("Documents in this workspace")
    if not st.session_state.workspace:
        st.info("No documents yet. Upload files above to create your temporary RAG workspace.")
    else:
        for digest, item in list(st.session_state.workspace.items()):
            col1, col2, col3 = st.columns([5, 2, 1])
            col1.write(f"📄 **{item['name']}**")
            col2.caption(f"{len(item['chunks'])} chunks · {item['size'] / 1024:.1f} KB")
            if col3.button("Remove", key=f"remove_{digest}"):
                del st.session_state.workspace[digest]
                rebuild_session_index()
                st.session_state.chat_history = []
                st.rerun()

with chat_tab:
    st.subheader("Ask your documents")
    if not st.session_state.workspace or st.session_state.vector_store is None:
        st.info("Add at least one document in the Documents tab before asking questions.")
    else:
        for message in st.session_state.chat_history:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
                if message.get("sources"):
                    with st.expander("Sources used"):
                        for source in message["sources"]:
                            st.markdown(f"- **[{source['source_id']}] {source['source']}** · {source.get('page_label', 'Location not available')}")

        question = st.chat_input("Ask a question about your uploaded documents...")
        if question:
            st.session_state.chat_history.append({"role": "user", "content": question})
            with st.chat_message("user"):
                st.markdown(question)
            with st.chat_message("assistant"):
                start = time.perf_counter()
                try:
                    with st.spinner("Searching your documents and generating an answer..."):
                        answer, retrieved = generate_answer(question, st.session_state.vector_store)
                    st.markdown(answer)
                    st.caption(f"Generated in {time.perf_counter() - start:.2f} seconds")
                    with st.expander("Sources used"):
                        for source in retrieved:
                            st.markdown(f"- **[{source['source_id']}] {source['source']}** · {source.get('page_label', 'Location not available')} · similarity {source['score']:.3f}")
                            st.caption(source["text"][:900])
                    st.session_state.chat_history.append({"role": "assistant", "content": answer, "sources": retrieved})
                except Exception as exc:
                    st.error(f"Could not generate an answer: {exc}")
                    st.session_state.chat_history.append({"role": "assistant", "content": f"I couldn't complete the request: {exc}"})
