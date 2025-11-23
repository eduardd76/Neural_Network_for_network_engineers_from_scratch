'use client'

import { useState } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { CheckCircle, Lightbulb } from 'lucide-react'

interface ConceptBlockProps {
  block: {
    id: string
    title?: string
    content: string
  }
  onComplete: () => void
}

export default function ConceptBlock({ block, onComplete }: ConceptBlockProps) {
  const [isRead, setIsRead] = useState(false)

  const handleMarkAsRead = () => {
    setIsRead(true)
    onComplete()
  }

  return (
    <div className="space-y-6">
      {block.title && (
        <div className="flex items-start gap-3">
          <Lightbulb className="mt-1 h-6 w-6 flex-shrink-0 text-yellow-500" />
          <h2 className="text-2xl font-bold text-gray-900">{block.title}</h2>
        </div>
      )}

      <div className="prose prose-blue max-w-none">
        <ReactMarkdown remarkPlugins={[remarkGfm]}>
          {block.content}
        </ReactMarkdown>
      </div>

      <div className="flex justify-end">
        <button
          onClick={handleMarkAsRead}
          disabled={isRead}
          className={`flex items-center gap-2 rounded-lg px-6 py-3 font-semibold transition-all ${
            isRead
              ? 'bg-green-100 text-green-700 cursor-default'
              : 'bg-blue-600 text-white hover:bg-blue-700'
          }`}
        >
          <CheckCircle className="h-5 w-5" />
          {isRead ? 'Completed' : 'Mark as Read'}
        </button>
      </div>
    </div>
  )
}
