from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import shutil
import os
from pathlib import Path
from rag_engine import HybridRAGEngine
from models import QueryRequest, QueryResponse

app = FastAPI(title="Hybrid RAG Assistant API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = HybridRAGEngine()

@app.get("/")
async def root():
    return {"message": "Hybrid RAG Assistant (Local + Web) is running!"}

@app.post("/query", response_model=QueryResponse)
async def query_rag(request: QueryRequest):
    try:
        use_web = getattr(request, "use_web", True)
        answer = engine.query(request.question, use_web=use_web)

        if not isinstance(answer, str):
            answer = str(answer)

        return QueryResponse(answer=answer)

    except Exception as e:
        return QueryResponse(answer=f"Backend Error: {e}")


@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    data_dir = Path("../data")
    data_dir.mkdir(exist_ok=True)
    file_path = data_dir / file.filename
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    return {"message": f"Uploaded: {file.filename}"}

@app.post("/reindex")
async def reindex():
    engine._build_vectorstore()
    return {"message": "Knowledge base updated!"}
