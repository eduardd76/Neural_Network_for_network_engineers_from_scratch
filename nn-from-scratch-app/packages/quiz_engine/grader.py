"""
Quiz Grader - Evaluates quiz submissions
"""

import json
import os
from typing import Dict, Any, List
from .question_types import QuestionType, Quiz, Question
from ..lesson_runtime.sandbox import PythonSandbox


class QuizGrader:
    """Grade quiz submissions"""

    def __init__(self):
        self.sandbox = PythonSandbox()
        self.quizzes = self._load_quizzes()

    def _load_quizzes(self) -> Dict[str, Quiz]:
        """Load predefined quizzes"""
        quizzes = {}

        # Define quizzes for each lesson
        quizzes['lesson01_problem_exploration'] = self._create_lesson01_quiz()
        quizzes['lesson02_preprocessing'] = self._create_lesson02_quiz()
        quizzes['lesson03_architecture'] = self._create_lesson03_quiz()
        quizzes['lesson04_training'] = self._create_lesson04_quiz()
        quizzes['lesson05_evaluation'] = self._create_lesson05_quiz()
        quizzes['lesson06_deployment'] = self._create_lesson06_quiz()

        return quizzes

    def grade_quiz(self, lesson_id: str, quiz_id: str, answers: Dict[str, Any]) -> Dict[str, Any]:
        """
        Grade a quiz submission

        Returns:
            Dict with: score, max_score, feedback, passed
        """
        quiz_key = f"{lesson_id}"
        if quiz_key not in self.quizzes:
            raise ValueError(f"Quiz not found for lesson {lesson_id}")

        quiz = self.quizzes[quiz_key]
        feedback = []
        score = 0.0
        max_score = sum(q.points for q in quiz.questions)

        for question in quiz.questions:
            user_answer = answers.get(question.id)
            result = self._grade_question(question, user_answer)

            if result['correct']:
                score += question.points

            feedback.append({
                'question_id': question.id,
                'correct': result['correct'],
                'feedback': result['feedback'],
                'explanation': question.explanation
            })

        passed = (score / max_score) >= quiz.passing_score

        return {
            'score': score,
            'max_score': max_score,
            'percentage': (score / max_score) * 100,
            'feedback': feedback,
            'passed': passed
        }

    def _grade_question(self, question: Question, user_answer: Any) -> Dict[str, Any]:
        """Grade a single question"""
        if question.type == QuestionType.MULTIPLE_CHOICE:
            return self._grade_multiple_choice(question, user_answer)
        elif question.type == QuestionType.CODE_COMPLETION:
            return self._grade_code_completion(question, user_answer)
        elif question.type == QuestionType.TRUE_FALSE:
            return self._grade_true_false(question, user_answer)
        elif question.type == QuestionType.FILL_BLANK:
            return self._grade_fill_blank(question, user_answer)
        else:
            return {'correct': False, 'feedback': 'Unknown question type'}

    def _grade_multiple_choice(self, question: Question, user_answer: Any) -> Dict[str, Any]:
        """Grade multiple choice question"""
        correct = user_answer == question.correct_answer

        if correct:
            feedback = "✓ Correct!"
        else:
            feedback = f"✗ Incorrect. The correct answer was: {question.options[question.correct_answer]}"

        return {'correct': correct, 'feedback': feedback}

    def _grade_true_false(self, question: Question, user_answer: bool) -> Dict[str, Any]:
        """Grade true/false question"""
        correct = user_answer == question.correct_answer

        if correct:
            feedback = "✓ Correct!"
        else:
            feedback = f"✗ Incorrect. The answer is {question.correct_answer}."

        return {'correct': correct, 'feedback': feedback}

    def _grade_fill_blank(self, question: Question, user_answer: str) -> Dict[str, Any]:
        """Grade fill in the blank"""
        user_answer = str(user_answer).strip().lower()
        correct_answer = str(question.correct_answer).strip().lower()

        correct = user_answer == correct_answer

        if correct:
            feedback = "✓ Correct!"
        else:
            feedback = f"✗ Incorrect. Expected: {question.correct_answer}"

        return {'correct': correct, 'feedback': feedback}

    def _grade_code_completion(self, question: Question, user_code: str) -> Dict[str, Any]:
        """Grade code completion question"""
        if not question.test_cases:
            return {'correct': False, 'feedback': 'No test cases defined'}

        passed_tests = 0
        failed_tests = []

        for idx, test_case in enumerate(question.test_cases):
            # Prepare code with test
            full_code = user_code + "\n" + test_case.get('test_code', '')

            result = self.sandbox.execute(full_code, test_case.get('context', {}))

            if result['success']:
                # Check if test passed
                expected = test_case.get('expected')
                actual = result.get('metrics', {}).get('result')

                if expected is not None and actual == expected:
                    passed_tests += 1
                elif expected is None:
                    # If no expected value, just check for no errors
                    passed_tests += 1
            else:
                failed_tests.append({
                    'test': idx + 1,
                    'error': result.get('error', 'Unknown error')
                })

        all_passed = passed_tests == len(question.test_cases)

        if all_passed:
            feedback = f"✓ All {len(question.test_cases)} test cases passed!"
        else:
            feedback = f"✗ {passed_tests}/{len(question.test_cases)} test cases passed."
            if failed_tests:
                feedback += f" Failed tests: {[t['test'] for t in failed_tests]}"

        return {'correct': all_passed, 'feedback': feedback}

    # Quiz definitions for each lesson

    def _create_lesson01_quiz(self) -> Quiz:
        """Create quiz for lesson 1"""
        return Quiz(
            id="quiz01",
            lesson_id="lesson01_problem_exploration",
            title="Problem Exploration Quiz",
            description="Test your understanding of the network drop prediction problem",
            questions=[
                Question(
                    id="q1_1",
                    type=QuestionType.MULTIPLE_CHOICE,
                    question="What is the goal of our neural network?",
                    options=[
                        "Predict network bandwidth",
                        "Predict when a network will drop packets",
                        "Monitor CPU usage",
                        "Count packet errors"
                    ],
                    correct_answer=1,
                    explanation="We're building a model to predict network packet drops based on various metrics.",
                    points=1.0
                ),
                Question(
                    id="q1_2",
                    type=QuestionType.MULTIPLE_CHOICE,
                    question="Which two metrics were most correlated with drops in our baseline?",
                    options=[
                        "Bandwidth and CPU",
                        "Queue utilization and latency",
                        "Error rate and packets",
                        "CPU and error rate"
                    ],
                    correct_answer=1,
                    explanation="Queue utilization > 75% AND latency > 5ms were the key indicators.",
                    points=1.0
                ),
                Question(
                    id="q1_3",
                    type=QuestionType.TRUE_FALSE,
                    question="Simple threshold rules captured all the complex patterns in the data.",
                    correct_answer=False,
                    explanation="Simple rules don't capture complex interactions - that's why we need neural networks!",
                    points=1.0
                )
            ],
            passing_score=0.7
        )

    def _create_lesson02_quiz(self) -> Quiz:
        """Create quiz for lesson 2"""
        return Quiz(
            id="quiz02",
            lesson_id="lesson02_preprocessing",
            title="Data Preprocessing Quiz",
            description="Test your knowledge of data preprocessing",
            questions=[
                Question(
                    id="q2_1",
                    type=QuestionType.MULTIPLE_CHOICE,
                    question="Why do we normalize/standardize features?",
                    options=[
                        "To make the data look pretty",
                        "To ensure all features are on similar scales for better training",
                        "To reduce dataset size",
                        "To add more features"
                    ],
                    correct_answer=1,
                    explanation="Normalization puts features on similar scales, helping the network train more efficiently.",
                    points=1.0
                ),
                Question(
                    id="q2_2",
                    type=QuestionType.FILL_BLANK,
                    question="What percentage of data is typically used for training? (Enter just the number)",
                    correct_answer="70",
                    explanation="A common split is 70% training, 15% validation, 15% test.",
                    points=1.0
                )
            ],
            passing_score=0.7
        )

    def _create_lesson03_quiz(self) -> Quiz:
        """Create quiz for lesson 3"""
        return Quiz(
            id="quiz03",
            lesson_id="lesson03_architecture",
            title="Neural Network Architecture Quiz",
            description="Test your understanding of network architecture",
            questions=[
                Question(
                    id="q3_1",
                    type=QuestionType.MULTIPLE_CHOICE,
                    question="What does ReLU activation do?",
                    options=[
                        "Returns max(0, x)",
                        "Returns 1 / (1 + e^-x)",
                        "Returns x^2",
                        "Returns log(x)"
                    ],
                    correct_answer=0,
                    explanation="ReLU (Rectified Linear Unit) returns max(0, x), passing positive values and zeroing negatives.",
                    points=1.0
                ),
                Question(
                    id="q3_2",
                    type=QuestionType.MULTIPLE_CHOICE,
                    question="Why use Sigmoid activation in the output layer?",
                    options=[
                        "It's faster than ReLU",
                        "It squashes output to [0, 1] for binary probability",
                        "It prevents overfitting",
                        "It adds non-linearity"
                    ],
                    correct_answer=1,
                    explanation="Sigmoid maps any input to [0, 1], perfect for binary classification probabilities.",
                    points=1.0
                ),
                Question(
                    id="q3_3",
                    type=QuestionType.CODE_COMPLETION,
                    question="Complete the forward pass for a simple neuron with ReLU activation:",
                    starter_code="def forward(x, weights, bias):\n    # Your code here\n    pass",
                    solution_code="def forward(x, weights, bias):\n    z = sum([x[i] * weights[i] for i in range(len(x))]) + bias\n    return max(0, z)",
                    test_cases=[
                        {
                            'test_code': '\n_metrics["result"] = forward([1, 2], [0.5, 0.5], 0)',
                            'expected': 1.5,
                            'context': {}
                        }
                    ],
                    explanation="A neuron computes weighted sum + bias, then applies activation.",
                    points=2.0
                )
            ],
            passing_score=0.7
        )

    def _create_lesson04_quiz(self) -> Quiz:
        """Create quiz for lesson 4"""
        return Quiz(
            id="quiz04",
            lesson_id="lesson04_training",
            title="Training Process Quiz",
            description="Test your knowledge of neural network training",
            questions=[
                Question(
                    id="q4_1",
                    type=QuestionType.MULTIPLE_CHOICE,
                    question="What does the learning rate control?",
                    options=[
                        "How fast the network predicts",
                        "How big the weight update steps are",
                        "The number of neurons",
                        "The activation function"
                    ],
                    correct_answer=1,
                    explanation="Learning rate controls the size of weight updates during training.",
                    points=1.0
                ),
                Question(
                    id="q4_2",
                    type=QuestionType.TRUE_FALSE,
                    question="A higher learning rate always leads to better results.",
                    correct_answer=False,
                    explanation="Too high learning rate can cause instability; too low is slow. Balance is key!",
                    points=1.0
                )
            ],
            passing_score=0.7
        )

    def _create_lesson05_quiz(self) -> Quiz:
        """Create quiz for lesson 5"""
        return Quiz(
            id="quiz05",
            lesson_id="lesson05_evaluation",
            title="Model Evaluation Quiz",
            description="Test your understanding of model evaluation",
            questions=[
                Question(
                    id="q5_1",
                    type=QuestionType.MULTIPLE_CHOICE,
                    question="What does accuracy measure?",
                    options=[
                        "How fast the model runs",
                        "The percentage of correct predictions",
                        "The model size",
                        "The loss value"
                    ],
                    correct_answer=1,
                    explanation="Accuracy is the proportion of correct predictions out of all predictions.",
                    points=1.0
                )
            ],
            passing_score=0.7
        )

    def _create_lesson06_quiz(self) -> Quiz:
        """Create quiz for lesson 6"""
        return Quiz(
            id="quiz06",
            lesson_id="lesson06_deployment",
            title="Deployment Quiz",
            description="Test your knowledge of model deployment",
            questions=[
                Question(
                    id="q6_1",
                    type=QuestionType.MULTIPLE_CHOICE,
                    question="Why do we save model weights?",
                    options=[
                        "To make the file bigger",
                        "To use the trained model without retraining",
                        "To visualize the architecture",
                        "To reduce accuracy"
                    ],
                    correct_answer=1,
                    explanation="Saved weights allow us to reuse a trained model without training from scratch.",
                    points=1.0
                )
            ],
            passing_score=0.7
        )
