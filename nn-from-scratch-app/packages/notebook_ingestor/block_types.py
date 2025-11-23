"""
Block type definitions for lesson structure
"""

from enum import Enum
from typing import Dict, List, Optional, Any
from pydantic import BaseModel


class BlockType(str, Enum):
    """Types of lesson blocks"""
    CONCEPT = "concept"  # Markdown explanation
    CODE = "code"  # Editable code cell
    EXPERIMENT = "experiment"  # Interactive parameter playground
    VISUALIZATION = "visualization"  # Charts and plots
    QUIZ = "quiz"  # MCQ or coding challenge
    CHECKPOINT = "checkpoint"  # Progress checkpoint


class Parameter(BaseModel):
    """Interactive parameter definition"""
    name: str
    label: str
    type: str  # slider, select, checkbox
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    step: Optional[float] = None
    default: Any = None
    options: Optional[List[str]] = None


class LessonBlock(BaseModel):
    """Structured lesson block"""
    id: str
    type: BlockType
    title: Optional[str] = None
    content: str  # Markdown or code
    metadata: Dict[str, Any] = {}

    # For code blocks
    code: Optional[str] = None
    language: str = "python"
    editable: bool = True

    # For experiments
    parameters: Optional[List[Parameter]] = None
    visualization_type: Optional[str] = None

    # For quizzes
    questions: Optional[List[Dict[str, Any]]] = None

    # For checkpoints
    required_completion: float = 0.8  # 80% of blocks


class Lesson(BaseModel):
    """Complete lesson structure"""
    id: str
    title: str
    description: str
    difficulty: str  # beginner, intermediate, advanced
    estimated_time: str  # e.g., "45 minutes"
    prerequisites: List[str] = []
    learning_objectives: List[str] = []
    blocks: List[LessonBlock] = []
    experiments: List[Dict[str, Any]] = []
    quiz_count: int = 0
    completion_criteria: Dict[str, Any] = {}
