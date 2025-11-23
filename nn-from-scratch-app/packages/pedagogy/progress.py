"""
Progress Tracker - Manages user progress through lessons
"""

import json
import os
from typing import Dict, Any, List, Optional
from datetime import datetime
from pydantic import BaseModel


class BlockProgress(BaseModel):
    """Progress for a single lesson block"""
    block_id: str
    completed: bool = False
    attempts: int = 0
    last_attempt: Optional[datetime] = None
    time_spent: float = 0.0  # seconds


class LessonProgress(BaseModel):
    """Progress for a complete lesson"""
    lesson_id: str
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    blocks: Dict[str, BlockProgress] = {}
    quiz_scores: Dict[str, float] = {}
    experiments_completed: List[str] = []
    total_time: float = 0.0  # seconds


class UserProgress(BaseModel):
    """Overall user progress"""
    user_id: str
    lessons: Dict[str, LessonProgress] = {}
    current_lesson: Optional[str] = None
    unlocked_lessons: List[str] = []
    total_time: float = 0.0
    achievements: List[str] = []
    created_at: datetime = None
    last_active: datetime = None


class ProgressTracker:
    """Track and manage user progress"""

    def __init__(self, storage_path: Optional[str] = None):
        if storage_path is None:
            storage_path = os.path.join(os.path.dirname(__file__), '../../../.progress')

        self.storage_path = storage_path
        os.makedirs(storage_path, exist_ok=True)

        self.lesson_order = [
            'lesson01_problem_exploration',
            'lesson02_preprocessing',
            'lesson03_architecture',
            'lesson04_training',
            'lesson05_evaluation',
            'lesson06_deployment'
        ]

    def get_user_progress(self, user_id: str) -> UserProgress:
        """Get or create user progress"""
        progress_file = os.path.join(self.storage_path, f"{user_id}.json")

        if os.path.exists(progress_file):
            with open(progress_file, 'r') as f:
                data = json.load(f)
                return UserProgress(**data)
        else:
            # Create new progress
            progress = UserProgress(
                user_id=user_id,
                unlocked_lessons=[self.lesson_order[0]],  # First lesson unlocked
                current_lesson=self.lesson_order[0],
                created_at=datetime.now(),
                last_active=datetime.now()
            )
            self._save_progress(progress)
            return progress

    def update_progress(
        self,
        user_id: str,
        lesson_id: str,
        block_id: str,
        completed: bool
    ):
        """Update progress for a specific block"""
        progress = self.get_user_progress(user_id)

        # Initialize lesson progress if needed
        if lesson_id not in progress.lessons:
            progress.lessons[lesson_id] = LessonProgress(
                lesson_id=lesson_id,
                started_at=datetime.now()
            )

        lesson_progress = progress.lessons[lesson_id]

        # Update block progress
        if block_id not in lesson_progress.blocks:
            lesson_progress.blocks[block_id] = BlockProgress(block_id=block_id)

        block_progress = lesson_progress.blocks[block_id]
        block_progress.completed = completed
        block_progress.attempts += 1
        block_progress.last_attempt = datetime.now()

        # Check if lesson is complete
        if self._is_lesson_complete(lesson_progress):
            lesson_progress.completed_at = datetime.now()
            self._unlock_next_lesson(progress, lesson_id)

        progress.last_active = datetime.now()
        self._save_progress(progress)

    def record_quiz_score(
        self,
        user_id: str,
        lesson_id: str,
        quiz_id: str,
        score: float
    ):
        """Record quiz score"""
        progress = self.get_user_progress(user_id)

        if lesson_id not in progress.lessons:
            progress.lessons[lesson_id] = LessonProgress(
                lesson_id=lesson_id,
                started_at=datetime.now()
            )

        lesson_progress = progress.lessons[lesson_id]
        lesson_progress.quiz_scores[quiz_id] = score

        # Check for achievements
        if score >= 1.0:
            self._award_achievement(progress, f"perfect_quiz_{lesson_id}")

        self._save_progress(progress)

    def record_experiment(
        self,
        user_id: str,
        lesson_id: str,
        experiment_id: str
    ):
        """Record experiment completion"""
        progress = self.get_user_progress(user_id)

        if lesson_id not in progress.lessons:
            progress.lessons[lesson_id] = LessonProgress(
                lesson_id=lesson_id,
                started_at=datetime.now()
            )

        lesson_progress = progress.lessons[lesson_id]

        if experiment_id not in lesson_progress.experiments_completed:
            lesson_progress.experiments_completed.append(experiment_id)

        self._save_progress(progress)

    def get_lesson_progress_percentage(self, user_id: str, lesson_id: str) -> float:
        """Calculate lesson completion percentage"""
        progress = self.get_user_progress(user_id)

        if lesson_id not in progress.lessons:
            return 0.0

        lesson_progress = progress.lessons[lesson_id]
        total_blocks = len(lesson_progress.blocks)

        if total_blocks == 0:
            return 0.0

        completed_blocks = sum(
            1 for block in lesson_progress.blocks.values()
            if block.completed
        )

        return (completed_blocks / total_blocks) * 100

    def get_overall_progress_percentage(self, user_id: str) -> float:
        """Calculate overall completion percentage"""
        progress = self.get_user_progress(user_id)
        total_lessons = len(self.lesson_order)

        completed_lessons = sum(
            1 for lesson_id in self.lesson_order
            if lesson_id in progress.lessons
            and progress.lessons[lesson_id].completed_at is not None
        )

        return (completed_lessons / total_lessons) * 100

    def _is_lesson_complete(self, lesson_progress: LessonProgress) -> bool:
        """Check if lesson is complete"""
        # Lesson is complete if most blocks are done and quiz passed
        if not lesson_progress.blocks:
            return False

        completed_blocks = sum(
            1 for block in lesson_progress.blocks.values()
            if block.completed
        )
        completion_rate = completed_blocks / len(lesson_progress.blocks)

        # Check quiz scores
        quiz_passed = True
        if lesson_progress.quiz_scores:
            quiz_passed = all(score >= 0.7 for score in lesson_progress.quiz_scores.values())

        return completion_rate >= 0.8 and quiz_passed

    def _unlock_next_lesson(self, progress: UserProgress, completed_lesson: str):
        """Unlock the next lesson"""
        try:
            current_index = self.lesson_order.index(completed_lesson)
            if current_index < len(self.lesson_order) - 1:
                next_lesson = self.lesson_order[current_index + 1]
                if next_lesson not in progress.unlocked_lessons:
                    progress.unlocked_lessons.append(next_lesson)
                    self._award_achievement(progress, f"completed_{completed_lesson}")
        except ValueError:
            pass

    def _award_achievement(self, progress: UserProgress, achievement: str):
        """Award an achievement"""
        if achievement not in progress.achievements:
            progress.achievements.append(achievement)

    def _save_progress(self, progress: UserProgress):
        """Save progress to file"""
        progress_file = os.path.join(self.storage_path, f"{progress.user_id}.json")

        # Convert datetime objects to strings
        data = json.loads(progress.json())

        with open(progress_file, 'w') as f:
            json.dump(data, f, indent=2)
