from utils.config import CHUNK_SIZE, CHUNK_OVERLAP


def chunk_documents(pages: list[dict]) -> list[dict]:
    """Split extracted document pages into overlapping chunks, retaining source metadata."""
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = []
    for page in pages:
        for index, text in enumerate(splitter.split_text(page["text"])):
            chunks.append({
                "text": text,
                "source": page["source"],
                "page": page.get("page"),
                "file_type": page.get("file_type", "unknown"),
                "chunk_in_page": index + 1,
            })
    return chunks
