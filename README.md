# EduGov-AI — Chat with Your Documents

EduGov-AI is a general-purpose, multi-document Retrieval-Augmented Generation (RAG) application. Users upload their own readable documents and ask natural-language questions grounded in those files.

## Features

- Upload multiple PDF, DOCX, TXT and Markdown files in one workspace.
- Ask questions across all uploaded documents in one conversation.
- Retrieve semantically relevant passages using Sentence Transformers and an in-memory FAISS index.
- Generate document-grounded answers using Google Gemini, with source document and page references where available.
- Add or remove files during a session, or clear the complete workspace.
- Lightweight application startup: no corpus, embedding model, FAISS index or Gemini request is initialized at startup.

## Architecture

1. Streamlit starts and displays the empty workspace.
2. When the user adds files, the app extracts text from each file.
3. Text is split into overlapping chunks while retaining source and page metadata.
4. The Sentence Transformers model is loaded lazily and reused in memory.
5. Embeddings are normalized and added to a temporary FAISS `IndexFlatIP` index (inner product over normalized vectors, equivalent to cosine similarity).
6. On each question, the query is embedded, relevant chunks are retrieved, and Gemini generates an answer using those excerpts only.
7. The app displays source references and retrieved excerpts.

## Supported formats and limitations

- **PDF:** text-based/selectable PDFs via `pypdf`; scanned/image-only PDFs need OCR, which is not included yet.
- **DOCX:** paragraphs and tables via `python-docx`; Word page numbers are not reliably available, so the source document is shown without page numbers.
- **TXT / MD / Markdown:** UTF-8 text.
- Legacy `.doc`, `.docm`, Excel, PowerPoint, HTML and image files are not currently supported.

## Setup (Python 3.12 recommended)

```bash
python -m venv .venv
```

Windows:
```bash
.venv\Scripts\activate
```

macOS/Linux:
```bash
source .venv/bin/activate
```

Install dependencies:
```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Create `.env` in the project root by copying `.env.example`, then add your Gemini API key:

```env
GOOGLE_API_KEY=your_actual_key
```

Run:
```bash
python -m streamlit run app.py
```

## Privacy and storage behaviour

Uploaded file bytes, extracted text, chunk metadata, embeddings, and the FAISS index are kept in Streamlit session state / server memory for the active session. The application does **not** write uploaded files, embeddings, or FAISS indexes to the project directory or a persistent database. The **Clear entire workspace** control clears the app's references to the current session data. This is not a guarantee of forensic secure erasure from server memory, infrastructure logs, backups, or hosting-provider systems. Deploy only with a hosting and privacy setup appropriate for the documents being uploaded.

## Performance notes

- Initial Streamlit startup does not load the embedding model or process any files.
- The first upload may take longer because it downloads/loads the Sentence Transformers model (unless already cached by the host) and creates embeddings.
- The embedding model is cached in the running Python process and reused for later uploads and queries.
- Larger documents and more files require more processing time and server memory. Configure upload limits and hosting resources accordingly.

## Project structure

```text
EduGov-AI/
├── app.py
├── utils/
│   ├── __init__.py
│   ├── config.py
│   ├── document_loader.py
│   ├── chunker.py
│   ├── embedder.py
│   ├── vector_store.py
│   ├── gemini.py
│   └── rag.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Important deployment note

For Streamlit Community Cloud, add `GOOGLE_API_KEY` under the app's Secrets settings rather than committing a `.env` file. The first upload can incur model initialization latency and memory usage. Do not upload confidential documents unless your deployment's data handling and privacy requirements have been reviewed.
