<<<<<<< HEAD
# AI Interview Coach

Full-stack AI Interview Coach web application built with **React.js (Vite)**, **Python FastAPI**, **Google Gemini API**, **LangChain + RAG**, **FAISS**, and **SQLite**.

## Features
- Upload PDF Resume and paste/upload Job Description
- AI gap & match analysis using Google Gemini
- LangChain + FAISS vector indexing per interview session
- Personalized interview questions grounded in Resume & JD
- Voice-based mock interviews (Web Speech API STT & TTS with text fallback)
- Adaptive follow-up questions based on previous answers
- Per-answer evaluation & comprehensive Performance Report persisted in SQLite

## Prerequisites
- **Python 3.10+**
- **Node.js 18+**
- **Google Gemini API Key**

## Backend Setup (`backend/`)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
# Edit .env and set GEMINI_API_KEY=<your-key>
uvicorn app.main:app --reload --port 8000
```

## Frontend Setup (`frontend/`)
```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

Open `http://localhost:5173` in Chrome or Edge for full Web Speech API voice support.
=======
# AI-INTERVIEW-COACH
An AI-powered interview preparation platform that analyzes resumes and job descriptions using Gemini AI and RAG, generates personalized interview questions, conducts voice-based mock interviews, and evaluates candidate performance with detailed feedback.
>>>>>>> f89be197a34ff2cf911b7226a064671171c384bc
