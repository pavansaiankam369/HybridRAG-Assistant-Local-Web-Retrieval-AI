import os
import shutil
from langchain_community.document_loaders import (
    DirectoryLoader, TextLoader, PyPDFLoader,
    Docx2txtLoader, UnstructuredMarkdownLoader
)
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

from langchain_google_genai import (
    GoogleGenerativeAIEmbeddings,
    ChatGoogleGenerativeAI
)

DATA_DIR = "../data"
VECTOR_DB_DIR = "../chroma_db"

EMBEDDING_MODEL = "text-embedding-004"
LLM_MODEL = "gemini-2.0-flash"   # or gemini-2.0-pro

class HybridRAGEngine:
    def __init__(self):
        os.makedirs(DATA_DIR, exist_ok=True)
        os.makedirs(VECTOR_DB_DIR, exist_ok=True)

        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError(
                "GOOGLE_API_KEY is not set. Please export it before running."
            )

                
        self.embedding = GoogleGenerativeAIEmbeddings(
            model=EMBEDDING_MODEL,
            api_key=api_key
        )

        self.llm = ChatGoogleGenerativeAI(
            model=LLM_MODEL,
            temperature=0,
            api_key=api_key
        )

        self.search_tool = DuckDuckGoSearchRun()
        self.vectorstore = None
        self.retriever = None
        self._init_vectorstore()

    def _init_vectorstore(self):
        if os.path.exists(VECTOR_DB_DIR) and os.listdir(VECTOR_DB_DIR):
            print("Loading existing vector store...")
            self.vectorstore = Chroma(
                persist_directory=VECTOR_DB_DIR,
                embedding_function=self.embedding,
            )
        else:
            print(" Building vector store from documents...")
            self._build_vectorstore()

        self.retriever = (
            self.vectorstore.as_retriever(search_kwargs={"k": 3})
            if self.vectorstore
            else None
        )

    def _build_vectorstore(self):
        loaders = [
            DirectoryLoader(DATA_DIR, glob="**/*.txt", loader_cls=TextLoader),
            DirectoryLoader(DATA_DIR, glob="**/*.pdf", loader_cls=PyPDFLoader),
            DirectoryLoader(DATA_DIR, glob="**/*.md", loader_cls=UnstructuredMarkdownLoader),
            DirectoryLoader(DATA_DIR, glob="**/*.docx", loader_cls=Docx2txtLoader),
        ]

        docs = []
        for loader in loaders:
            try:
                docs.extend(loader.load())
            except Exception as e:
                print(f"Error loading files with {loader}: {e}")

        if not docs:
            print("No documents found in ./data")
            self.vectorstore = Chroma(
                embedding_function=self.embedding,
                persist_directory=VECTOR_DB_DIR,
            )
            return

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=500, chunk_overlap=50
        )
        chunks = splitter.split_documents(docs)

        if chunks:
            self.vectorstore = Chroma.from_documents(
                documents=chunks,
                embedding=self.embedding,
                persist_directory=VECTOR_DB_DIR,
            )
        else:
            self.vectorstore = Chroma(
                embedding_function=self.embedding,
                persist_directory=VECTOR_DB_DIR,
            )

    def _query_local(self, question: str):
        if not self.retriever:
            return "", False

        try:
            docs = self.retriever.invoke(question)
        except Exception as e:
            print(f"Error querying local DB: {e}")
            return "", False

        if not docs:
            return "", False

        context = "\n\n".join(doc.page_content for doc in docs)
        if len(context.strip()) < 20:
            return "", False

        prompt = ChatPromptTemplate.from_template(
                """Answer based ONLY on this context. If the context doesn't answer,
            say 'NOT_RELEVANT'.

            Context:
            {context}

            Question: {question}
            Answer:"""
        )

        chain = (
            {"context": lambda _: context, "question": RunnablePassthrough()}
            | prompt
            | self.llm
            | StrOutputParser()
        )

        answer = chain.invoke(question)
        is_relevant = "NOT_RELEVANT" not in answer
        return (answer if is_relevant else ""), is_relevant

    def _query_web(self, question: str):
        print("Falling back to web search...")
        try:
            results = self.search_tool.run(question)
        except Exception as e:
            return f"Error searching web: {e}"

        prompt = ChatPromptTemplate.from_template(
            """Answer using ONLY the following search results.
        If results are irrelevant, say:
        'I could not find current information on that.'

        Search Results:
        {context}

        Question: {question}
        Answer:"""
        )

        chain = (
            {"context": lambda _: results, "question": RunnablePassthrough()}
            | prompt
            | self.llm
            | StrOutputParser()
        )

        return chain.invoke(question)
    def query(self, question: str, use_web: bool = True):
        local_answer, ok = self._query_local(question)
        if ok:
            return f"(From your files)\n\n{local_answer}"

        if use_web:
            web = self._query_web(question) or ""
            return f" (From the web)\n\n{web}"

        return "I don't have that information in your files."
    
