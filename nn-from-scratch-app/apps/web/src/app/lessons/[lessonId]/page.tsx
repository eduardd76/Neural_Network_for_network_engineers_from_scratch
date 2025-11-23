'use client'

import { useEffect, useState } from 'react'
import { useParams, useRouter } from 'next/navigation'
import { motion, AnimatePresence } from 'framer-motion'
import {
  ArrowLeft,
  ArrowRight,
  CheckCircle,
  Play,
  RotateCcw,
  Sparkles,
  BookOpen,
  Trophy
} from 'lucide-react'
import CodeBlock from '@/components/CodeBlock'
import ConceptBlock from '@/components/ConceptBlock'
import ExperimentBlock from '@/components/ExperimentBlock'
import QuizBlock from '@/components/QuizBlock'
import VisualizationBlock from '@/components/VisualizationBlock'

interface LessonBlock {
  id: string
  type: string
  title?: string
  content: string
  code?: string
  editable?: boolean
  parameters?: any[]
  questions?: any[]
}

interface Lesson {
  id: string
  title: string
  description: string
  difficulty: string
  estimated_time: string
  learning_objectives: string[]
  blocks: LessonBlock[]
  experiments: any[]
  quiz_count: number
}

export default function LessonPage() {
  const params = useParams()
  const router = useRouter()
  const lessonId = params.lessonId as string

  const [lesson, setLesson] = useState<Lesson | null>(null)
  const [loading, setLoading] = useState(true)
  const [currentBlockIndex, setCurrentBlockIndex] = useState(0)
  const [completedBlocks, setCompletedBlocks] = useState<Set<string>>(new Set())
  const [showCelebration, setShowCelebration] = useState(false)

  useEffect(() => {
    if (lessonId) {
      fetchLesson()
    }
  }, [lessonId])

  const fetchLesson = async () => {
    try {
      const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
      const response = await fetch(`${API_URL}/api/lessons/${lessonId}`)
      const data = await response.json()
      setLesson(data)
    } catch (error) {
      console.error('Failed to fetch lesson:', error)
    } finally {
      setLoading(false)
    }
  }

  const markBlockComplete = (blockId: string) => {
    setCompletedBlocks((prev) => new Set([...prev, blockId]))

    // Show celebration on first completion
    if (!completedBlocks.has(blockId)) {
      setShowCelebration(true)
      setTimeout(() => setShowCelebration(false), 2000)
    }
  }

  const goToNextBlock = () => {
    if (lesson && currentBlockIndex < lesson.blocks.length - 1) {
      setCurrentBlockIndex(currentBlockIndex + 1)
    }
  }

  const goToPreviousBlock = () => {
    if (currentBlockIndex > 0) {
      setCurrentBlockIndex(currentBlockIndex - 1)
    }
  }

  const progressPercentage = lesson
    ? (completedBlocks.size / lesson.blocks.length) * 100
    : 0

  if (loading) {
    return (
      <div className="flex h-screen items-center justify-center">
        <div className="text-center">
          <div className="mb-4 h-16 w-16 animate-spin rounded-full border-4 border-blue-600 border-t-transparent"></div>
          <p className="text-gray-600">Loading lesson...</p>
        </div>
      </div>
    )
  }

  if (!lesson) {
    return (
      <div className="flex h-screen items-center justify-center">
        <div className="text-center">
          <p className="text-xl text-gray-600">Lesson not found</p>
          <button
            onClick={() => router.push('/')}
            className="mt-4 text-blue-600 hover:underline"
          >
            Return to home
          </button>
        </div>
      </div>
    )
  }

  const currentBlock = lesson.blocks[currentBlockIndex]

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="sticky top-0 z-50 border-b bg-white shadow-sm">
        <div className="mx-auto max-w-7xl px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <button
                onClick={() => router.push('/')}
                className="flex items-center gap-2 text-gray-600 hover:text-gray-900"
              >
                <ArrowLeft className="h-5 w-5" />
                <span className="hidden md:inline">Back</span>
              </button>
              <div>
                <h1 className="text-xl font-bold text-gray-900">{lesson.title}</h1>
                <p className="text-sm text-gray-600">{lesson.difficulty} • {lesson.estimated_time}</p>
              </div>
            </div>

            {/* Progress */}
            <div className="flex items-center gap-4">
              <div className="hidden md:block">
                <div className="text-sm font-semibold text-gray-700">
                  {completedBlocks.size} / {lesson.blocks.length} completed
                </div>
                <div className="mt-1 h-2 w-48 overflow-hidden rounded-full bg-gray-200">
                  <motion.div
                    className="h-full bg-green-500"
                    initial={{ width: 0 }}
                    animate={{ width: `${progressPercentage}%` }}
                    transition={{ duration: 0.5 }}
                  />
                </div>
              </div>
              {progressPercentage === 100 && (
                <Trophy className="h-6 w-6 text-yellow-500" />
              )}
            </div>
          </div>
        </div>
      </header>

      {/* Celebration */}
      <AnimatePresence>
        {showCelebration && (
          <motion.div
            initial={{ opacity: 0, scale: 0.8 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.8 }}
            className="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-20"
          >
            <div className="rounded-2xl bg-white p-8 text-center shadow-xl">
              <Sparkles className="mx-auto mb-4 h-16 w-16 text-yellow-500" />
              <h2 className="text-2xl font-bold text-gray-900">Great job!</h2>
              <p className="mt-2 text-gray-600">Block completed</p>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Main Content */}
      <div className="mx-auto max-w-7xl px-6 py-8">
        <div className="grid gap-8 lg:grid-cols-4">
          {/* Sidebar - Learning Objectives */}
          <aside className="lg:col-span-1">
            <div className="sticky top-24 rounded-xl border bg-white p-6 shadow-sm">
              <div className="mb-4 flex items-center gap-2 text-blue-600">
                <BookOpen className="h-5 w-5" />
                <h3 className="font-bold">Learning Objectives</h3>
              </div>
              <ul className="space-y-2">
                {lesson.learning_objectives.map((objective, index) => (
                  <li key={index} className="flex gap-2 text-sm text-gray-700">
                    <CheckCircle className="mt-0.5 h-4 w-4 flex-shrink-0 text-green-500" />
                    <span>{objective}</span>
                  </li>
                ))}
              </ul>

              {/* Block Navigation */}
              <div className="mt-6 border-t pt-6">
                <h4 className="mb-3 font-semibold text-gray-900">Blocks</h4>
                <div className="space-y-2">
                  {lesson.blocks.map((block, index) => (
                    <button
                      key={block.id}
                      onClick={() => setCurrentBlockIndex(index)}
                      className={`w-full rounded-lg px-3 py-2 text-left text-sm transition-colors ${
                        index === currentBlockIndex
                          ? 'bg-blue-100 text-blue-700 font-semibold'
                          : completedBlocks.has(block.id)
                          ? 'bg-green-50 text-green-700'
                          : 'text-gray-600 hover:bg-gray-100'
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <span>Block {index + 1}</span>
                        {completedBlocks.has(block.id) && (
                          <CheckCircle className="h-4 w-4 text-green-600" />
                        )}
                      </div>
                    </button>
                  ))}
                </div>
              </div>
            </div>
          </aside>

          {/* Main Content Area */}
          <main className="lg:col-span-3">
            <AnimatePresence mode="wait">
              <motion.div
                key={currentBlock.id}
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: -20 }}
                transition={{ duration: 0.3 }}
                className="rounded-xl border bg-white p-8 shadow-sm"
              >
                {/* Block Content */}
                {currentBlock.type === 'concept' && (
                  <ConceptBlock
                    block={currentBlock}
                    onComplete={() => markBlockComplete(currentBlock.id)}
                  />
                )}

                {currentBlock.type === 'code' && (
                  <CodeBlock
                    block={currentBlock}
                    lessonId={lesson.id}
                    onComplete={() => markBlockComplete(currentBlock.id)}
                  />
                )}

                {currentBlock.type === 'experiment' && (
                  <ExperimentBlock
                    block={currentBlock}
                    lessonId={lesson.id}
                    onComplete={() => markBlockComplete(currentBlock.id)}
                  />
                )}

                {currentBlock.type === 'visualization' && (
                  <VisualizationBlock
                    block={currentBlock}
                    lessonId={lesson.id}
                    onComplete={() => markBlockComplete(currentBlock.id)}
                  />
                )}

                {currentBlock.type === 'quiz' && (
                  <QuizBlock
                    block={currentBlock}
                    lessonId={lesson.id}
                    onComplete={() => markBlockComplete(currentBlock.id)}
                  />
                )}

                {/* Navigation */}
                <div className="mt-8 flex items-center justify-between border-t pt-6">
                  <button
                    onClick={goToPreviousBlock}
                    disabled={currentBlockIndex === 0}
                    className="flex items-center gap-2 rounded-lg border px-4 py-2 font-semibold transition-colors disabled:opacity-50 disabled:cursor-not-allowed hover:bg-gray-50"
                  >
                    <ArrowLeft className="h-4 w-4" />
                    Previous
                  </button>

                  <span className="text-sm text-gray-600">
                    Block {currentBlockIndex + 1} of {lesson.blocks.length}
                  </span>

                  {currentBlockIndex === lesson.blocks.length - 1 ? (
                    <button
                      onClick={() => router.push('/')}
                      className="flex items-center gap-2 rounded-lg bg-green-600 px-4 py-2 font-semibold text-white transition-colors hover:bg-green-700"
                    >
                      Complete Lesson
                      <CheckCircle className="h-4 w-4" />
                    </button>
                  ) : (
                    <button
                      onClick={goToNextBlock}
                      className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 font-semibold text-white transition-colors hover:bg-blue-700"
                    >
                      Next
                      <ArrowRight className="h-4 w-4" />
                    </button>
                  )}
                </div>
              </motion.div>
            </AnimatePresence>
          </main>
        </div>
      </div>
    </div>
  )
}
