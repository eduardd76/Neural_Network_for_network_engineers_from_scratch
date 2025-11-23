"""
FastAPI Backend for Neural Networks Learning Platform
Handles lesson loading, code execution, and visualization generation
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import sys
import os

# Add packages to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '../../packages'))

from notebook_ingestor.parser import NotebookParser
from lesson_runtime.executor import CodeExecutor
from quiz_engine.grader import QuizGrader
from pedagogy.progress import ProgressTracker

app = FastAPI(
    title="Neural Networks Learning Platform API",
    description="Backend API for interactive neural networks course",
    version="1.0.0"
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
notebook_parser = NotebookParser()
code_executor = CodeExecutor()
quiz_grader = QuizGrader()
progress_tracker = ProgressTracker()


# Request/Response Models
class ExecuteCodeRequest(BaseModel):
    code: str
    lesson_id: str
    cell_id: str
    context: Optional[Dict[str, Any]] = None


class ExecuteCodeResponse(BaseModel):
    success: bool
    output: str
    plots: List[str]
    metrics: Optional[Dict[str, float]] = None
    error: Optional[str] = None


class QuizSubmissionRequest(BaseModel):
    lesson_id: str
    quiz_id: str
    answers: Dict[str, Any]
    user_id: str


class QuizSubmissionResponse(BaseModel):
    score: float
    max_score: float
    feedback: List[Dict[str, Any]]
    passed: bool


class ProgressUpdateRequest(BaseModel):
    user_id: str
    lesson_id: str
    block_id: str
    completed: bool


# Endpoints

@app.get("/")
async def root():
    return {
        "message": "Neural Networks Learning Platform API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "services": ["parser", "executor", "grader"]}


@app.get("/api/lessons")
async def list_lessons():
    """Get list of all available lessons"""
    lessons = notebook_parser.get_lesson_list()
    return {"lessons": lessons}


@app.get("/api/lessons/{lesson_id}")
async def get_lesson(lesson_id: str):
    """Get full lesson content with blocks"""
    try:
        lesson = notebook_parser.parse_lesson(lesson_id)
        return lesson
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Lesson {lesson_id} not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/execute", response_model=ExecuteCodeResponse)
async def execute_code(request: ExecuteCodeRequest):
    """Execute Python code in sandboxed environment"""
    try:
        result = await code_executor.execute(
            code=request.code,
            lesson_id=request.lesson_id,
            cell_id=request.cell_id,
            context=request.context or {}
        )
        return result
    except Exception as e:
        return ExecuteCodeResponse(
            success=False,
            output="",
            plots=[],
            error=str(e)
        )


@app.post("/api/quiz/submit", response_model=QuizSubmissionResponse)
async def submit_quiz(request: QuizSubmissionRequest):
    """Grade quiz submission"""
    try:
        result = quiz_grader.grade_quiz(
            lesson_id=request.lesson_id,
            quiz_id=request.quiz_id,
            answers=request.answers
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/progress/update")
async def update_progress(request: ProgressUpdateRequest):
    """Update user progress for a lesson block"""
    try:
        progress_tracker.update_progress(
            user_id=request.user_id,
            lesson_id=request.lesson_id,
            block_id=request.block_id,
            completed=request.completed
        )
        return {"success": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/progress/{user_id}")
async def get_progress(user_id: str):
    """Get user's overall progress"""
    try:
        progress = progress_tracker.get_user_progress(user_id)
        return progress
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/experiments/{lesson_id}")
async def get_experiments(lesson_id: str):
    """Get available parameter experiments for a lesson"""
    try:
        experiments = notebook_parser.get_lesson_experiments(lesson_id)
        return {"experiments": experiments}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
