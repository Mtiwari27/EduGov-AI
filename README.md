# 🎓 EduGov-AI | AI-Powered Government Document Assistant

An intelligent **Retrieval-Augmented Generation (RAG)** based document retrieval system designed for the **Higher & Technical Education (HTE) Department, Government of Maharashtra**.

EduGov-AI helps users retrieve relevant information from government documents through natural-language queries. By combining semantic search with Generative AI, the system provides context-aware answers along with relevant source references.

---

## 🚀 Key Features

- **AI-Powered Question Answering:** Ask questions in natural language and receive context-aware responses.
- **Semantic Search:** Retrieve relevant information based on the meaning of a query rather than relying only on keyword matching.
- **Efficient Retrieval with FAISS:** Use vector similarity search to identify relevant document information.
- **Google Gemini Integration:** Generate meaningful responses using retrieved context.
- **Source References:** Display relevant document references to help users trace the information.
- **Interactive Interface:** Simple and user-friendly web interface built using Streamlit.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Interactive web application |
| Sentence Transformers | Text embedding generation |
| FAISS | Vector similarity search |
| Google Gemini API | Context-aware response generation |
| RAG | Retrieval-Augmented Generation architecture |

---

## ⚙️ System Architecture & Workflow

EduGov-AI follows a Retrieval-Augmented Generation (RAG) pipeline, combining information retrieval with large language model-based response generation.

```mermaid
flowchart TD
    A["User enters a question"] --> B["Streamlit Interface"]
    B --> C["Sentence Transformers"]
    C --> D["Query Embedding"]
    D --> E["FAISS Similarity Search"]
    E --> F["Retrieve Relevant Document Information"]
    F --> G["Context + Question Prompt"]
    G --> H["Google Gemini"]
    H --> I["Generated Answer"]
    I --> J["Answer + Source References"]
    J --> K["Display Results in Streamlit"]
```

### How It Works

1. **User Query:** The user enters a question through the Streamlit interface.
2. **Query Embedding:** Sentence Transformers convert the question into a numerical vector representation.
3. **Similarity Search:** FAISS compares the query embedding with stored document embeddings to retrieve relevant information.
4. **Context Preparation:** The retrieved information is combined with the user's question to construct a contextual prompt.
5. **Response Generation:** Google Gemini processes the prompt and generates a context-aware answer.
6. **Source References:** Relevant source references are displayed alongside the generated response.

---

## 🧠 Understanding RAG

Retrieval-Augmented Generation (RAG) combines two major processes:

- **Retrieval:** Finds relevant information from an external knowledge source.
- **Generation:** Uses a Large Language Model (LLM) to generate an answer based on the retrieved information.

Instead of depending entirely on the model's pre-trained knowledge, RAG provides relevant external context to help generate more grounded responses.

---

## 💻 Installation & Setup

Follow these steps to run EduGov-AI locally.

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/EduGov-AI.git
```

### 2. Navigate to the Project Directory

```bash
cd EduGov-AI
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it:

**Windows**
```bash
venv\Scripts\activate
```

**macOS / Linux**
```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure API Credentials

Configure your Google Gemini API key using environment variables or Streamlit secrets, depending on the application's implementation.

**Important:** Never upload API keys, passwords, or other credentials to GitHub.

### 6. Run the Application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal to access the application.

---

## 📁 Project Structure

```text
EduGov-AI/
│
├── utils/
│   ├── __init__.py
│   ├── chunker.py
│   ├── config.py
│   ├── document_loader.py
│   ├── embedder.py
│   ├── gemini.py
│   ├── rag.py
│   └── vector_store.py
│
├── .env.example
├── .gitignore
├── app.py
├── README.md
└── requirements.txt
```

*Note: Update this structure to match the actual files and folders in your repository.*

---

## 🔮 Future Enhancements

- Improve retrieval accuracy and response relevance.
- Expand document coverage within the HTE Department domain.
- Enhance source attribution and answer traceability.
- Improve response time and overall application performance.
- Introduce additional features for a better user experience.

---

## 👨‍💻 Author

**Mukund Tiwari**

[GitHub](https://github.com/Mtiwari27) · [LinkedIn](https://www.linkedin.com/in/mukund-tiwari-656275262/)

---

⭐ If you find this project interesting, consider giving the repository a star!
