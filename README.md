# Hybrid RAG Assistant

A powerful, hybrid AI assistant that combines **local document knowledge** (RAG - Retrieval Generated Augmented) with **real-time web search** capabilities. Built with FastAPI, LangChain, and Google Gemini.

## 🚀 Features

-   **Hybrid Search**: Automatically answers from your local files (`PDF`, `TXT`, `MD`, `DOCX`). If the answer isn't found locally, it seamlessly falls back to DuckDuckGo web search.
-   **Local Knowledge Base**: Upload your documents to build a private vector database using ChromaDB.
-   **Modern Tech Stack**: Powered by **Google Gemini 2.0 Flash** for fast and accurate responses.
-   **Simple Interface**: Clean HTML/JS frontend to interact with the assistant.
-   **Easy Deployment**: Includes a one-click starter script for Windows.

## 🛠️ Technologies

-   **Backend**: Python, FastAPI, Uvicorn
-   **AI/LLM**: Google Gemini (via `langchain-google-genai`), DuckDuckGo Search
-   **RAG**: LangChain, ChromaDB, Unstructured
-   **Frontend**: HTML5, Vanilla JavaScript

## 📋 Prerequisites

-   **Python 3.8+** installed on your system.
-   A **Google API Key** (Get one from [Google AI Studio](https://aistudio.google.com/)).

## ⚙️ Installation & Setup

1.  **Clone the repository** (if you haven't already):
    ```bash
    git clone <repository-url>
    cd rag_assistant
    ```

2.  **Set your Google API Key**:
    You need to set the `GOOGLE_API_KEY` environment variable.
    *   **Windows (Command Prompt)**: `set GOOGLE_API_KEY=your_api_key_here`
    *   **Windows (PowerShell)**: `$env:GOOGLE_API_KEY="your_api_key_here"`
    *   **Linux/Mac**: `export GOOGLE_API_KEY=your_api_key_here`

    *(Alternatively, you can create a `.env` file in the `backend` folder, though you'll need to install `python-dotenv` and modify the code to load it).*

## 🏃 Usage

### 1. Start the Application
The easiest way to run the app on Windows is using the provided batch script:
```cmd
run_app.bat
```
This script will:
-   Create a virtual environment (`venv`) if it doesn't exist.
-   Install dependencies from `requirements.txt`.
-   Start the **FastAPI Backend** (port 8000).
-   Start the **Frontend** server (port 3000).

### 2. Access the Assistant
Open your browser and navigate to:
**http://localhost:3000**

### 3. Using the App
-   **Ask Questions**: Type your query in the input box. The assistant will check your local documents first.
-   **Upload Documents**: Use the upload section to add new files (`.pdf`, `.txt`, `.docx`, `.md`) to your knowledge base.
-   **Reindex**: If you add files manually to the `backend/data` folder, click "Reindex" to update the vector database.

## 📂 Project Structure

```
rag_assistant/
├── backend/
│   ├── main.py             # FastAPI application entry point
│   ├── rag_engine.py       # RAG logic (LangChain, ChromaDB, Gemini)
│   ├── models.py           # Pydantic data models
│   ├── requirements.txt    # Python dependencies
│   ├── chroma_db/          # (Created at runtime) Vector database storage
│   └── data/               # (Created at runtime) Uploaded documents
├── frontend/
│   └── index.html          # User Interface
├── .gitignore              # Git exclusion file
├── run_app.bat             # Windows startup script
└── README.md               # Project documentation
```

## 🔧 API Documentation

The backend provides automatic interactive documentation. Once running, visit:
**http://localhost:8000/docs**
