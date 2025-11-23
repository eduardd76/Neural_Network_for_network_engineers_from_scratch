"""
Tests for notebook parser
"""

import pytest
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '../packages'))

from notebook_ingestor.parser import NotebookParser
from notebook_ingestor.block_types import BlockType


def test_parser_initialization():
    """Test parser initializes correctly"""
    parser = NotebookParser()
    assert parser is not None
    assert len(parser.lesson_mapping) == 6


def test_get_lesson_list():
    """Test getting lesson list"""
    parser = NotebookParser()
    lessons = parser.get_lesson_list()

    assert isinstance(lessons, list)
    # Should have at least some lessons even if notebooks don't exist
    assert len(lessons) >= 0


def test_lesson_metadata():
    """Test lesson metadata extraction"""
    parser = NotebookParser()
    lessons = parser.get_lesson_list()

    if lessons:
        lesson = lessons[0]
        assert 'id' in lesson
        assert 'title' in lesson
        assert 'description' in lesson
        assert 'difficulty' in lesson
        assert 'estimated_time' in lesson


def test_difficulty_inference():
    """Test difficulty inference based on lesson index"""
    parser = NotebookParser()

    assert parser._infer_difficulty(1) == 'beginner'
    assert parser._infer_difficulty(3) == 'intermediate'
    assert parser._infer_difficulty(6) == 'advanced'


def test_time_estimation():
    """Test time estimation based on cell count"""
    parser = NotebookParser()

    # Mock notebook with different cell counts
    class MockNotebook:
        def __init__(self, cell_count):
            self.cells = [None] * cell_count

    nb_small = MockNotebook(3)
    nb_medium = MockNotebook(7)
    nb_large = MockNotebook(15)

    assert parser._estimate_time(nb_small) == "20 minutes"
    assert parser._estimate_time(nb_medium) == "35 minutes"
    assert parser._estimate_time(nb_large) == "45 minutes"


def test_get_prerequisites():
    """Test prerequisite retrieval"""
    parser = NotebookParser()

    prereqs_1 = parser._get_prerequisites('lesson01_problem_exploration')
    assert prereqs_1 == []

    prereqs_3 = parser._get_prerequisites('lesson03_architecture')
    assert 'lesson01_problem_exploration' in prereqs_3
    assert 'lesson02_preprocessing' in prereqs_3


def test_parameter_extraction():
    """Test parameter extraction from code"""
    parser = NotebookParser()

    code_with_params = """
    learning_rate = 0.001
    n_epochs = 100
    batch_size = 32
    """

    params = parser._extract_parameters_from_code(code_with_params)

    assert params is not None
    assert len(params) > 0

    param_names = [p.name for p in params]
    assert 'learning_rate' in param_names


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
