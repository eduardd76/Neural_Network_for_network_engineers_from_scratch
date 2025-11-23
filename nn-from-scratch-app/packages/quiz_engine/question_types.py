"""
Question type definitions
"""

from enum import Enum
from typing import List, Dict, Any, Optional
from pydantic import BaseModel


class QuestionType(str, Enum):
    """Types of quiz questions"""
    MULTIPLE_CHOICE = "multiple_choice"
    CODE_COMPLETION = "code_completion"
    TRUE_FALSE = "true_false"
    FILL_BLANK = "fill_blank"


class Question(BaseModel):
    """Quiz question structure"""
    id: str
    type: QuestionType
    question: str
    points: float = 1.0

    # For multiple choice
    options: Optional[List[str]] = None
    correct_answer: Optional[Any] = None

    # For code questions
    starter_code: Optional[str] = None
    solution_code: Optional[str] = None
    test_cases: Optional[List[Dict[str, Any]]] = None

    # Feedback
    explanation: str = ""
    hint: Optional[str] = None


class Quiz(BaseModel):
    """Complete quiz structure"""
    id: str
    lesson_id: str
    title: str
    description: str
    questions: List[Question]
    passing_score: float = 0.7
    time_limit: Optional[int] = None  # minutes
    attempts_allowed: int = 3
