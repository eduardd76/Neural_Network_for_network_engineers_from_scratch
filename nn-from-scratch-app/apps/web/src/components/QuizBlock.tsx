'use client'

import { useState } from 'react'
import { CheckCircle, XCircle, HelpCircle, Send } from 'lucide-react'

interface Question {
  id: string
  type: string
  question: string
  options?: string[]
  correct_answer?: any
  explanation?: string
}

interface QuizBlockProps {
  block: {
    id: string
    title?: string
    questions?: Question[]
  }
  lessonId: string
  onComplete: () => void
}

export default function QuizBlock({ block, lessonId, onComplete }: QuizBlockProps) {
  const [answers, setAnswers] = useState<Record<string, any>>({})
  const [submitted, setSubmitted] = useState(false)
  const [results, setResults] = useState<any>(null)

  const updateAnswer = (questionId: string, value: any) => {
    setAnswers((prev) => ({ ...prev, [questionId]: value }))
  }

  const submitQuiz = async () => {
    try {
      const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
      const response = await fetch(`${API_URL}/api/quiz/submit`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          lesson_id: lessonId,
          quiz_id: block.id,
          answers,
          user_id: 'demo_user',
        }),
      })

      const result = await response.json()
      setResults(result)
      setSubmitted(true)

      if (result.passed) {
        onComplete()
      }
    } catch (error) {
      console.error('Failed to submit quiz:', error)
    }
  }

  const allAnswered =
    block.questions?.every((q) => answers[q.id] !== undefined) || false

  return (
    <div className="space-y-6">
      <div className="flex items-start gap-3">
        <HelpCircle className="mt-1 h-6 w-6 flex-shrink-0 text-blue-600" />
        <div>
          <h2 className="text-2xl font-bold text-gray-900">
            {block.title || 'Quiz'}
          </h2>
          <p className="mt-1 text-gray-600">
            Test your understanding of the concepts
          </p>
        </div>
      </div>

      {/* Questions */}
      <div className="space-y-6">
        {block.questions?.map((question, index) => (
          <div
            key={question.id}
            className="rounded-lg border border-gray-300 bg-white p-6"
          >
            <div className="mb-4">
              <span className="mr-2 inline-block rounded-full bg-blue-100 px-3 py-1 text-sm font-semibold text-blue-700">
                Question {index + 1}
              </span>
              {submitted && results && (
                <span
                  className={`ml-2 inline-block rounded-full px-3 py-1 text-sm font-semibold ${
                    results.feedback[index]?.correct
                      ? 'bg-green-100 text-green-700'
                      : 'bg-red-100 text-red-700'
                  }`}
                >
                  {results.feedback[index]?.correct ? '✓ Correct' : '✗ Incorrect'}
                </span>
              )}
            </div>

            <p className="mb-4 text-lg font-medium text-gray-900">
              {question.question}
            </p>

            {/* Multiple Choice */}
            {question.type === 'multiple_choice' && question.options && (
              <div className="space-y-2">
                {question.options.map((option, optIndex) => (
                  <label
                    key={optIndex}
                    className={`flex cursor-pointer items-center gap-3 rounded-lg border p-4 transition-colors ${
                      answers[question.id] === optIndex
                        ? 'border-blue-500 bg-blue-50'
                        : 'border-gray-300 hover:bg-gray-50'
                    } ${submitted ? 'cursor-default' : ''}`}
                  >
                    <input
                      type="radio"
                      name={question.id}
                      value={optIndex}
                      checked={answers[question.id] === optIndex}
                      onChange={(e) =>
                        updateAnswer(question.id, parseInt(e.target.value))
                      }
                      disabled={submitted}
                      className="h-4 w-4"
                    />
                    <span className="text-gray-900">{option}</span>
                  </label>
                ))}
              </div>
            )}

            {/* True/False */}
            {question.type === 'true_false' && (
              <div className="space-y-2">
                {[true, false].map((value) => (
                  <label
                    key={String(value)}
                    className={`flex cursor-pointer items-center gap-3 rounded-lg border p-4 transition-colors ${
                      answers[question.id] === value
                        ? 'border-blue-500 bg-blue-50'
                        : 'border-gray-300 hover:bg-gray-50'
                    } ${submitted ? 'cursor-default' : ''}`}
                  >
                    <input
                      type="radio"
                      name={question.id}
                      checked={answers[question.id] === value}
                      onChange={() => updateAnswer(question.id, value)}
                      disabled={submitted}
                      className="h-4 w-4"
                    />
                    <span className="text-gray-900">
                      {value ? 'True' : 'False'}
                    </span>
                  </label>
                ))}
              </div>
            )}

            {/* Fill in the blank */}
            {question.type === 'fill_blank' && (
              <input
                type="text"
                value={answers[question.id] || ''}
                onChange={(e) => updateAnswer(question.id, e.target.value)}
                disabled={submitted}
                placeholder="Type your answer..."
                className="w-full rounded-lg border border-gray-300 px-4 py-2"
              />
            )}

            {/* Feedback */}
            {submitted && results && results.feedback[index] && (
              <div
                className={`mt-4 rounded-lg p-4 ${
                  results.feedback[index].correct
                    ? 'bg-green-50 text-green-900'
                    : 'bg-red-50 text-red-900'
                }`}
              >
                <p className="mb-2 font-semibold">
                  {results.feedback[index].feedback}
                </p>
                {question.explanation && (
                  <p className="text-sm">{question.explanation}</p>
                )}
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Submit Button */}
      {!submitted ? (
        <button
          onClick={submitQuiz}
          disabled={!allAnswered}
          className="flex items-center gap-2 rounded-lg bg-blue-600 px-6 py-3 font-semibold text-white transition-colors hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
        >
          <Send className="h-5 w-5" />
          Submit Quiz
        </button>
      ) : (
        <div
          className={`rounded-lg p-6 ${
            results.passed
              ? 'border-2 border-green-500 bg-green-50'
              : 'border-2 border-yellow-500 bg-yellow-50'
          }`}
        >
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-xl font-bold">
                Score: {results.percentage.toFixed(0)}%
              </h3>
              <p className="text-gray-700">
                {results.score} / {results.max_score} points
              </p>
            </div>
            <div>
              {results.passed ? (
                <CheckCircle className="h-12 w-12 text-green-600" />
              ) : (
                <XCircle className="h-12 w-12 text-yellow-600" />
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
