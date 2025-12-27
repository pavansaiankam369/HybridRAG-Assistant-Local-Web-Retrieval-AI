@echo off
setlocal

echo ==================================================
echo 🚀 Setting up Hybrid RAG Assistant
echo ==================================================

cd backend

:: Check if venv exists
if not exist "venv" (
    echo 📦 Creating virtual environment...
    python -m venv venv
)

:: Activate venv
echo 🔌 Activating virtual environment...
call venv\Scripts\activate.bat

:: Install dependencies
echo ⬇️ Installing dependencies...
pip install -r requirements.txt

:: Start Backend
echo.
echo ==================================================
echo 🔥 Starting Backend (FastAPI)
echo ==================================================
start "Hybrid RAG Backend" cmd /k "venv\Scripts\activate && uvicorn main:app  --reload"

:: Start Frontend
echo.
echo ==================================================
echo 🌐 Starting Frontend
echo ==================================================
cd ../frontend
start "Hybrid RAG Frontend" cmd /k "python -m http.server 3000"

echo.
echo ==================================================
echo ✅ App is running!
echo --------------------------------------------------
echo 📄 Frontend: http://localhost:3000
echo ⚙️ Backend API: http://localhost:8000/docs
echo ==================================================
echo.
echo Press any key to exit this launcher (servers will keep running)...
pause >nul
