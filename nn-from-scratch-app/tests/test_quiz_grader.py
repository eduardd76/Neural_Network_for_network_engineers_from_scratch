"""
Tests for quiz grading system
"""

import pytest
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '../packages'))

from quiz_engine.grader import QuizGrader
from quiz_engine.question_types import QuestionType


def test_grader_initialization():
    """Test grader initializes with quizzes"""
    grader = QuizGrader()
    assert grader is not None
    assert len(grader.quizzes) > 0


def test_multiple_choice_grading():
    """Test multiple choice question grading"""
    grader = QuizGrader()

    # Submit quiz for lesson01
    answers = {
        'q1_1': 1,  # Correct answer
        'q1_2': 1,  # Correct answer
        'q1_3': False,  # Correct answer
    }

    result = grader.grade_quiz(
        'lesson01_problem_exploration',
        'quiz01',
        answers
    )

    assert result['score'] == result['max_score']
    assert result['passed'] is True
    assert len(result['feedback']) == 3


def test_wrong_answers():
    """Test grading with wrong answers"""
    grader = QuizGrader()

    # Submit wrong answers
    answers = {
        'q1_1': 0,  # Wrong
        'q1_2': 0,  # Wrong
        'q1_3': True,  # Wrong
    }

    result = grader.grade_quiz(
        'lesson01_problem_exploration',
        'quiz01',
        answers
    )

    assert result['score'] == 0
    assert result['passed'] is False


def test_partial_score():
    """Test partial scoring"""
    grader = QuizGrader()

    # Mix of right and wrong answers
    answers = {
        'q1_1': 1,  # Correct
        'q1_2': 0,  # Wrong
        'q1_3': False,  # Correct
    }

    result = grader.grade_quiz(
        'lesson01_problem_exploration',
        'quiz01',
        answers
    )

    assert 0 < result['score'] < result['max_score']
    assert result['percentage'] > 0
    assert result['percentage'] < 100


def test_quiz_feedback():
    """Test that feedback is provided"""
    grader = QuizGrader()

    answers = {'q1_1': 1, 'q1_2': 1, 'q1_3': False}

    result = grader.grade_quiz(
        'lesson01_problem_exploration',
        'quiz01',
        answers
    )

    assert 'feedback' in result
    assert len(result['feedback']) > 0

    for feedback_item in result['feedback']:
        assert 'question_id' in feedback_item
        assert 'correct' in feedback_item
        assert 'feedback' in feedback_item


def test_all_lessons_have_quizzes():
    """Test that all lessons have quiz definitions"""
    grader = QuizGrader()

    expected_lessons = [
        'lesson01_problem_exploration',
        'lesson02_preprocessing',
        'lesson03_architecture',
        'lesson04_training',
        'lesson05_evaluation',
        'lesson06_deployment'
    ]

    for lesson_id in expected_lessons:
        assert lesson_id in grader.quizzes
        quiz = grader.quizzes[lesson_id]
        assert len(quiz.questions) > 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
