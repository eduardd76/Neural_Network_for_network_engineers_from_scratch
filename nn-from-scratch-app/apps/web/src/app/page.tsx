'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'
import { motion } from 'framer-motion'
import { Brain, Code, Sparkles, TrendingUp, Play, BookOpen } from 'lucide-react'

interface Lesson {
  id: string
  index: number
  title: string
  description: string
  difficulty: string
  estimated_time: string
  icon: string
}

export default function Home() {
  const [lessons, setLessons] = useState<Lesson[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchLessons()
  }, [])

  const fetchLessons = async () => {
    try {
      const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
      const response = await fetch(`${API_URL}/api/lessons`)
      const data = await response.json()
      setLessons(data.lessons)
    } catch (error) {
      console.error('Failed to fetch lessons:', error)
      // Fallback data for development
      setLessons([
        {
          id: 'lesson01_problem_exploration',
          index: 1,
          title: 'Problem Exploration',
          description: 'Understand the network drop prediction problem and explore the dataset',
          difficulty: 'beginner',
          estimated_time: '30 minutes',
          icon: '📊'
        },
        {
          id: 'lesson02_preprocessing',
          index: 2,
          title: 'Data Preprocessing',
          description: 'Learn to prepare and normalize data for neural networks',
          difficulty: 'beginner',
          estimated_time: '25 minutes',
          icon: '🔧'
        },
        {
          id: 'lesson03_architecture',
          index: 3,
          title: 'Neural Network Architecture',
          description: 'Build your first neural network from scratch',
          difficulty: 'intermediate',
          estimated_time: '45 minutes',
          icon: '🧠'
        },
        {
          id: 'lesson04_training',
          index: 4,
          title: 'Training Process',
          description: 'Master backpropagation and gradient descent',
          difficulty: 'intermediate',
          estimated_time: '40 minutes',
          icon: '⚡'
        },
        {
          id: 'lesson05_evaluation',
          index: 5,
          title: 'Model Evaluation',
          description: 'Evaluate model performance with proper metrics',
          difficulty: 'intermediate',
          estimated_time: '30 minutes',
          icon: '📈'
        },
        {
          id: 'lesson06_deployment',
          index: 6,
          title: 'Deployment',
          description: 'Deploy your neural network to production',
          difficulty: 'advanced',
          estimated_time: '35 minutes',
          icon: '🚀'
        }
      ])
    } finally {
      setLoading(false)
    }
  }

  const difficultyColors = {
    beginner: 'bg-green-100 text-green-800',
    intermediate: 'bg-yellow-100 text-yellow-800',
    advanced: 'bg-red-100 text-red-800'
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
      {/* Hero Section */}
      <section className="px-6 py-20 text-center">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
        >
          <div className="mb-6 flex justify-center">
            <Brain className="h-20 w-20 text-blue-600" />
          </div>
          <h1 className="mb-4 text-5xl font-bold gradient-text">
            Neural Networks from Scratch
          </h1>
          <p className="mx-auto max-w-2xl text-xl text-gray-600">
            Master neural networks through interactive lessons, live code execution,
            and beautiful visualizations. No heavy math required!
          </p>

          <div className="mt-10 flex justify-center gap-4">
            <Link
              href={`/lessons/${lessons[0]?.id || 'lesson01_problem_exploration'}`}
              className="flex items-center gap-2 rounded-lg bg-blue-600 px-8 py-4 font-semibold text-white transition-all hover:bg-blue-700 hover:shadow-lg"
            >
              <Play className="h-5 w-5" />
              Start Learning
            </Link>
            <button className="flex items-center gap-2 rounded-lg border-2 border-gray-300 bg-white px-8 py-4 font-semibold text-gray-700 transition-all hover:border-gray-400 hover:shadow-md">
              <BookOpen className="h-5 w-5" />
              Course Overview
            </button>
          </div>
        </motion.div>
      </section>

      {/* Features */}
      <section className="px-6 py-12">
        <div className="mx-auto max-w-6xl">
          <div className="grid gap-6 md:grid-cols-3">
            <FeatureCard
              icon={<Code className="h-8 w-8 text-blue-600" />}
              title="Live Code Execution"
              description="Write and run Python code directly in your browser with instant feedback"
            />
            <FeatureCard
              icon={<Sparkles className="h-8 w-8 text-purple-600" />}
              title="Interactive Experiments"
              description="Adjust parameters with sliders and see results update in real-time"
            />
            <FeatureCard
              icon={<TrendingUp className="h-8 w-8 text-green-600" />}
              title="Beautiful Visualizations"
              description="Understand concepts through animated diagrams and plots"
            />
          </div>
        </div>
      </section>

      {/* Lessons */}
      <section className="px-6 py-12">
        <div className="mx-auto max-w-6xl">
          <h2 className="mb-8 text-3xl font-bold text-gray-900">
            Course Curriculum
          </h2>

          {loading ? (
            <div className="text-center text-gray-500">Loading lessons...</div>
          ) : (
            <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
              {lessons.map((lesson, index) => (
                <motion.div
                  key={lesson.id}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.4, delay: index * 0.1 }}
                >
                  <Link href={`/lessons/${lesson.id}`}>
                    <div className="lesson-card group cursor-pointer">
                      <div className="mb-4 flex items-start justify-between">
                        <div className="flex items-center gap-3">
                          <span className="text-4xl">{lesson.icon}</span>
                          <div>
                            <div className="text-sm font-semibold text-gray-500">
                              Lesson {lesson.index}
                            </div>
                          </div>
                        </div>
                        <span className={`rounded-full px-3 py-1 text-xs font-semibold ${
                          difficultyColors[lesson.difficulty as keyof typeof difficultyColors]
                        }`}>
                          {lesson.difficulty}
                        </span>
                      </div>

                      <h3 className="mb-2 text-xl font-bold text-gray-900 group-hover:text-blue-600 transition-colors">
                        {lesson.title}
                      </h3>
                      <p className="mb-4 text-sm text-gray-600">
                        {lesson.description}
                      </p>

                      <div className="flex items-center justify-between text-sm text-gray-500">
                        <span>⏱️ {lesson.estimated_time}</span>
                        <span className="font-semibold text-blue-600 group-hover:underline">
                          Start →
                        </span>
                      </div>
                    </div>
                  </Link>
                </motion.div>
              ))}
            </div>
          )}
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t bg-white px-6 py-8 text-center text-gray-600">
        <p>Built with Next.js, FastAPI, and PyTorch</p>
      </footer>
    </div>
  )
}

function FeatureCard({ icon, title, description }: {
  icon: React.ReactNode
  title: string
  description: string
}) {
  return (
    <div className="rounded-xl border bg-white p-6 shadow-sm">
      <div className="mb-4">{icon}</div>
      <h3 className="mb-2 text-lg font-bold text-gray-900">{title}</h3>
      <p className="text-sm text-gray-600">{description}</p>
    </div>
  )
}
