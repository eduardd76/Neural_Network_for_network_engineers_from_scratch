'use client'

import CodeBlock from './CodeBlock'
import { BarChart3 } from 'lucide-react'

interface VisualizationBlockProps {
  block: {
    id: string
    title?: string
    code?: string
    editable?: boolean
  }
  lessonId: string
  onComplete: () => void
}

export default function VisualizationBlock({
  block,
  lessonId,
  onComplete,
}: VisualizationBlockProps) {
  return (
    <div className="space-y-6">
      <div className="flex items-start gap-3">
        <BarChart3 className="mt-1 h-6 w-6 flex-shrink-0 text-green-600" />
        <div>
          <h2 className="text-2xl font-bold text-gray-900">
            {block.title || 'Visualization'}
          </h2>
          <p className="mt-1 text-gray-600">
            Run the code to generate visualizations
          </p>
        </div>
      </div>

      <CodeBlock block={block} lessonId={lessonId} onComplete={onComplete} />
    </div>
  )
}
