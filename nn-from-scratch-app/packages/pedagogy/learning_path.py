"""
Learning Path - Defines the course structure and prerequisites
"""

from typing import Dict, List, Any, Optional
from pydantic import BaseModel


class LessonNode(BaseModel):
    """Node in the learning path"""
    id: str
    title: str
    prerequisites: List[str]
    difficulty: str
    estimated_time: str
    key_concepts: List[str]


class LearningPath:
    """Manages the learning path structure"""

    def __init__(self):
        self.lessons = self._build_lesson_structure()

    def _build_lesson_structure(self) -> Dict[str, LessonNode]:
        """Build the lesson dependency graph"""
        lessons = {
            'lesson01_problem_exploration': LessonNode(
                id='lesson01_problem_exploration',
                title='Problem Exploration',
                prerequisites=[],
                difficulty='beginner',
                estimated_time='30 minutes',
                key_concepts=[
                    'Binary classification',
                    'Feature analysis',
                    'Baseline models',
                    'Correlation analysis'
                ]
            ),
            'lesson02_preprocessing': LessonNode(
                id='lesson02_preprocessing',
                title='Data Preprocessing',
                prerequisites=['lesson01_problem_exploration'],
                difficulty='beginner',
                estimated_time='25 minutes',
                key_concepts=[
                    'Data normalization',
                    'Train-test split',
                    'Feature scaling',
                    'Data validation'
                ]
            ),
            'lesson03_architecture': LessonNode(
                id='lesson03_architecture',
                title='Neural Network Architecture',
                prerequisites=['lesson01_problem_exploration', 'lesson02_preprocessing'],
                difficulty='intermediate',
                estimated_time='45 minutes',
                key_concepts=[
                    'Neurons and layers',
                    'Activation functions',
                    'Network design',
                    'Forward propagation'
                ]
            ),
            'lesson04_training': LessonNode(
                id='lesson04_training',
                title='Training Process',
                prerequisites=['lesson03_architecture'],
                difficulty='intermediate',
                estimated_time='40 minutes',
                key_concepts=[
                    'Backpropagation',
                    'Gradient descent',
                    'Loss functions',
                    'Learning rate',
                    'Training loops'
                ]
            ),
            'lesson05_evaluation': LessonNode(
                id='lesson05_evaluation',
                title='Model Evaluation',
                prerequisites=['lesson04_training'],
                difficulty='intermediate',
                estimated_time='30 minutes',
                key_concepts=[
                    'Accuracy metrics',
                    'Precision and recall',
                    'Confusion matrix',
                    'Model validation'
                ]
            ),
            'lesson06_deployment': LessonNode(
                id='lesson06_deployment',
                title='Model Deployment',
                prerequisites=['lesson05_evaluation'],
                difficulty='advanced',
                estimated_time='35 minutes',
                key_concepts=[
                    'Model serialization',
                    'Inference optimization',
                    'Production deployment',
                    'Monitoring'
                ]
            )
        }
        return lessons

    def get_lesson(self, lesson_id: str) -> Optional[LessonNode]:
        """Get lesson node by ID"""
        return self.lessons.get(lesson_id)

    def get_prerequisites(self, lesson_id: str) -> List[str]:
        """Get prerequisites for a lesson"""
        lesson = self.lessons.get(lesson_id)
        return lesson.prerequisites if lesson else []

    def is_unlocked(self, lesson_id: str, completed_lessons: List[str]) -> bool:
        """Check if a lesson is unlocked based on completed lessons"""
        lesson = self.lessons.get(lesson_id)
        if not lesson:
            return False

        # Check if all prerequisites are completed
        return all(prereq in completed_lessons for prereq in lesson.prerequisites)

    def get_next_lesson(self, current_lesson: str) -> Optional[str]:
        """Get the next lesson in the path"""
        lesson_order = [
            'lesson01_problem_exploration',
            'lesson02_preprocessing',
            'lesson03_architecture',
            'lesson04_training',
            'lesson05_evaluation',
            'lesson06_deployment'
        ]

        try:
            current_index = lesson_order.index(current_lesson)
            if current_index < len(lesson_order) - 1:
                return lesson_order[current_index + 1]
        except ValueError:
            pass

        return None

    def get_all_lessons(self) -> List[LessonNode]:
        """Get all lessons in order"""
        lesson_order = [
            'lesson01_problem_exploration',
            'lesson02_preprocessing',
            'lesson03_architecture',
            'lesson04_training',
            'lesson05_evaluation',
            'lesson06_deployment'
        ]
        return [self.lessons[lid] for lid in lesson_order if lid in self.lessons]
