"""
Notebook Parser - Converts Jupyter notebooks to structured lessons
"""

import json
import os
import re
from typing import List, Dict, Any, Optional
import nbformat
from .block_types import BlockType, LessonBlock, Lesson, Parameter


class NotebookParser:
    """Parse Jupyter notebooks into lesson blocks"""

    def __init__(self, notebooks_path: Optional[str] = None):
        if notebooks_path is None:
            # Default to root notebooks directory
            self.notebooks_path = os.path.join(
                os.path.dirname(__file__),
                '../../../'
            )
        else:
            self.notebooks_path = notebooks_path

        self.lesson_mapping = {
            "Rick_01_problem_exploration_ipynb.ipynb": "lesson01_problem_exploration",
            "Rick_2_Data_Preprocessing.ipynb": "lesson02_preprocessing",
            "Rick_3_Neural_Network_Architecture.ipynb": "lesson03_architecture",
            "Rick_4_Training_Process.ipynb": "lesson04_training",
            "Rick_5_Model_Evaluation.ipynb": "lesson05_evaluation",
            "Rick_6_Deployment.ipynb": "lesson06_deployment"
        }

    def get_lesson_list(self) -> List[Dict[str, Any]]:
        """Get list of available lessons"""
        lessons = []
        for idx, (notebook, lesson_id) in enumerate(self.lesson_mapping.items(), 1):
            notebook_path = os.path.join(self.notebooks_path, notebook)
            if os.path.exists(notebook_path):
                lesson_meta = self._extract_lesson_metadata(notebook_path, lesson_id, idx)
                lessons.append(lesson_meta)
        return lessons

    def _extract_lesson_metadata(self, notebook_path: str, lesson_id: str, index: int) -> Dict[str, Any]:
        """Extract metadata from notebook"""
        with open(notebook_path, 'r', encoding='utf-8') as f:
            nb = nbformat.read(f, as_version=4)

        title = self._extract_title(nb)
        description = self._extract_description(nb)

        metadata = {
            "id": lesson_id,
            "index": index,
            "title": title,
            "description": description,
            "difficulty": self._infer_difficulty(index),
            "estimated_time": self._estimate_time(nb),
            "icon": self._get_lesson_icon(index)
        }
        return metadata

    def _extract_title(self, nb: nbformat.NotebookNode) -> str:
        """Extract title from first cell"""
        if nb.cells and nb.cells[0].cell_type == 'markdown':
            first_line = nb.cells[0].source.split('\n')[0]
            if first_line.startswith('#'):
                return first_line.strip('#').strip()

        # Fallback to searching for title in code comments
        for cell in nb.cells:
            if cell.cell_type == 'code':
                lines = cell.source.split('\n')
                for line in lines:
                    if 'Notebook' in line and ':' in line:
                        return line.split(':', 1)[1].strip()
        return "Untitled Lesson"

    def _extract_description(self, nb: nbformat.NotebookNode) -> str:
        """Extract description from notebook"""
        if len(nb.cells) > 1 and nb.cells[1].cell_type == 'markdown':
            return nb.cells[1].source.strip()
        return "Interactive lesson on neural networks"

    def _infer_difficulty(self, index: int) -> str:
        """Infer difficulty based on lesson index"""
        if index <= 2:
            return "beginner"
        elif index <= 4:
            return "intermediate"
        else:
            return "advanced"

    def _estimate_time(self, nb: nbformat.NotebookNode) -> str:
        """Estimate completion time based on content"""
        cell_count = len(nb.cells)
        if cell_count < 5:
            return "20 minutes"
        elif cell_count < 10:
            return "35 minutes"
        else:
            return "45 minutes"

    def _get_lesson_icon(self, index: int) -> str:
        """Get icon for lesson"""
        icons = ["📊", "🔧", "🧠", "⚡", "📈", "🚀"]
        return icons[index - 1] if index <= len(icons) else "📚"

    def parse_lesson(self, lesson_id: str) -> Lesson:
        """Parse a complete lesson from notebook"""
        # Find notebook file for lesson_id
        notebook_file = None
        for nb_file, lid in self.lesson_mapping.items():
            if lid == lesson_id:
                notebook_file = nb_file
                break

        if not notebook_file:
            raise FileNotFoundError(f"No notebook found for lesson {lesson_id}")

        notebook_path = os.path.join(self.notebooks_path, notebook_file)
        if not os.path.exists(notebook_path):
            raise FileNotFoundError(f"Notebook not found: {notebook_path}")

        with open(notebook_path, 'r', encoding='utf-8') as f:
            nb = nbformat.read(f, as_version=4)

        # Parse cells into blocks
        blocks = []
        block_counter = 0

        for idx, cell in enumerate(nb.cells):
            if cell.cell_type == 'markdown':
                # Check if this is a title or concept
                block = self._parse_markdown_cell(cell, lesson_id, block_counter, idx)
                if block:
                    blocks.append(block)
                    block_counter += 1

            elif cell.cell_type == 'code':
                # Parse code cell - might be code, experiment, or visualization
                block = self._parse_code_cell(cell, lesson_id, block_counter, idx)
                if block:
                    blocks.append(block)
                    block_counter += 1

        # Extract experiments
        experiments = self._extract_experiments(lesson_id, nb)

        # Create lesson object
        lesson_meta = self._extract_lesson_metadata(notebook_path, lesson_id,
                                                     list(self.lesson_mapping.values()).index(lesson_id) + 1)

        lesson = Lesson(
            id=lesson_id,
            title=lesson_meta['title'],
            description=lesson_meta['description'],
            difficulty=lesson_meta['difficulty'],
            estimated_time=lesson_meta['estimated_time'],
            prerequisites=self._get_prerequisites(lesson_id),
            learning_objectives=self._extract_learning_objectives(nb),
            blocks=blocks,
            experiments=experiments,
            quiz_count=len([b for b in blocks if b.type == BlockType.QUIZ]),
            completion_criteria={
                "min_quiz_score": 0.7,
                "required_experiments": 2
            }
        )

        return lesson

    def _parse_markdown_cell(self, cell: nbformat.NotebookNode,
                            lesson_id: str, block_id: int, cell_idx: int) -> Optional[LessonBlock]:
        """Parse markdown cell into concept block"""
        content = cell.source.strip()
        if not content:
            return None

        # Detect if this is a section header
        lines = content.split('\n')
        title = None
        if lines[0].startswith('#'):
            title = lines[0].strip('#').strip()
            content = '\n'.join(lines[1:]).strip()

        return LessonBlock(
            id=f"{lesson_id}_block_{block_id}",
            type=BlockType.CONCEPT,
            title=title,
            content=content,
            metadata={"cell_index": cell_idx}
        )

    def _parse_code_cell(self, cell: nbformat.NotebookNode,
                        lesson_id: str, block_id: int, cell_idx: int) -> Optional[LessonBlock]:
        """Parse code cell into code/experiment/viz block"""
        code = cell.source.strip()
        if not code:
            return None

        # Detect visualization code
        if any(keyword in code for keyword in ['plt.', 'fig,', 'sns.', 'plotly']):
            return LessonBlock(
                id=f"{lesson_id}_block_{block_id}",
                type=BlockType.VISUALIZATION,
                content=code,
                code=code,
                editable=True,
                metadata={
                    "cell_index": cell_idx,
                    "has_plots": True
                }
            )

        # Detect if this is an experiment (has parameters that could vary)
        params = self._extract_parameters_from_code(code)
        if params:
            return LessonBlock(
                id=f"{lesson_id}_block_{block_id}",
                type=BlockType.EXPERIMENT,
                content=code,
                code=code,
                editable=True,
                parameters=params,
                metadata={
                    "cell_index": cell_idx,
                    "is_interactive": True
                }
            )

        # Regular code block
        return LessonBlock(
            id=f"{lesson_id}_block_{block_id}",
            type=BlockType.CODE,
            content=code,
            code=code,
            editable=True,
            metadata={"cell_index": cell_idx}
        )

    def _extract_parameters_from_code(self, code: str) -> Optional[List[Parameter]]:
        """Extract tunable parameters from code"""
        params = []

        # Look for common ML parameters
        param_patterns = {
            r'learning_rate\s*=\s*([\d.]+)': Parameter(
                name='learning_rate', label='Learning Rate', type='slider',
                min_value=0.0001, max_value=0.1, step=0.0001, default=0.001
            ),
            r'n_epochs\s*=\s*(\d+)': Parameter(
                name='n_epochs', label='Epochs', type='slider',
                min_value=10, max_value=200, step=10, default=50
            ),
            r'batch_size\s*=\s*(\d+)': Parameter(
                name='batch_size', label='Batch Size', type='slider',
                min_value=8, max_value=128, step=8, default=32
            ),
            r'hidden.*=\s*(\d+)': Parameter(
                name='hidden_size', label='Hidden Units', type='slider',
                min_value=32, max_value=256, step=32, default=128
            ),
        }

        for pattern, param_template in param_patterns.items():
            if re.search(pattern, code):
                params.append(param_template)

        return params if params else None

    def _extract_experiments(self, lesson_id: str, nb: nbformat.NotebookNode) -> List[Dict[str, Any]]:
        """Extract predefined experiments for the lesson"""
        # Define experiments per lesson
        experiments_map = {
            "lesson03_architecture": [
                {
                    "id": "activation_compare",
                    "title": "Compare Activation Functions",
                    "description": "See how ReLU, Sigmoid, and Tanh affect learning",
                    "parameters": ["activation_function"],
                    "visualization": "loss_curve"
                }
            ],
            "lesson04_training": [
                {
                    "id": "learning_rate_exp",
                    "title": "Learning Rate Effect",
                    "description": "Adjust learning rate and observe convergence",
                    "parameters": ["learning_rate"],
                    "visualization": "loss_curve"
                },
                {
                    "id": "batch_size_exp",
                    "title": "Batch Size Impact",
                    "description": "See how batch size affects training stability",
                    "parameters": ["batch_size"],
                    "visualization": "loss_curve"
                }
            ]
        }

        return experiments_map.get(lesson_id, [])

    def _get_prerequisites(self, lesson_id: str) -> List[str]:
        """Get prerequisites for a lesson"""
        prereq_map = {
            "lesson01_problem_exploration": [],
            "lesson02_preprocessing": ["lesson01_problem_exploration"],
            "lesson03_architecture": ["lesson01_problem_exploration", "lesson02_preprocessing"],
            "lesson04_training": ["lesson03_architecture"],
            "lesson05_evaluation": ["lesson04_training"],
            "lesson06_deployment": ["lesson05_evaluation"]
        }
        return prereq_map.get(lesson_id, [])

    def _extract_learning_objectives(self, nb: nbformat.NotebookNode) -> List[str]:
        """Extract learning objectives from notebook"""
        # Look for sections with objectives, takeaways, etc.
        objectives = []

        for cell in nb.cells:
            if cell.cell_type == 'markdown':
                content = cell.source.lower()
                if any(keyword in content for keyword in ['objective', 'learn', 'understand', 'takeaway']):
                    # Extract bullet points
                    lines = cell.source.split('\n')
                    for line in lines:
                        if line.strip().startswith(('- ', '* ', '1️⃣', '2️⃣', '3️⃣', '4️⃣')):
                            obj = re.sub(r'^[-*\d️⃣]+\s*', '', line.strip())
                            if obj:
                                objectives.append(obj)

        return objectives[:5]  # Limit to 5 objectives

    def get_lesson_experiments(self, lesson_id: str) -> List[Dict[str, Any]]:
        """Get available experiments for a lesson"""
        lesson = self.parse_lesson(lesson_id)
        return lesson.experiments
