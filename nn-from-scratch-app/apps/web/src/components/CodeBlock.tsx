'use client'

import { useState } from 'react'
import Editor from '@monaco-editor/react'
import { Play, RotateCcw, CheckCircle, AlertCircle, Loader2 } from 'lucide-react'

interface CodeBlockProps {
  block: {
    id: string
    title?: string
    code?: string
    editable?: boolean
  }
  lessonId: string
  onComplete: () => void
}

export default function CodeBlock({ block, lessonId, onComplete }: CodeBlockProps) {
  const [code, setCode] = useState(block.code || '')
  const [output, setOutput] = useState('')
  const [plots, setPlots] = useState<string[]>([])
  const [error, setError] = useState('')
  const [isRunning, setIsRunning] = useState(false)
  const [hasRun, setHasRun] = useState(false)

  const runCode = async () => {
    setIsRunning(true)
    setError('')
    setOutput('')
    setPlots([])

    try {
      const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
      const response = await fetch(`${API_URL}/api/execute`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          code,
          lesson_id: lessonId,
          cell_id: block.id,
        }),
      })

      const result = await response.json()

      if (result.success) {
        setOutput(result.output)
        setPlots(result.plots || [])
        setHasRun(true)
        onComplete()
      } else {
        setError(result.error || 'Execution failed')
      }
    } catch (err) {
      setError('Failed to connect to server')
      console.error(err)
    } finally {
      setIsRunning(false)
    }
  }

  const resetCode = () => {
    setCode(block.code || '')
    setOutput('')
    setError('')
    setPlots([])
    setHasRun(false)
  }

  return (
    <div className="space-y-4">
      {block.title && (
        <h3 className="text-xl font-bold text-gray-900">{block.title}</h3>
      )}

      {/* Code Editor */}
      <div className="overflow-hidden rounded-lg border border-gray-300">
        <Editor
          height="300px"
          defaultLanguage="python"
          value={code}
          onChange={(value) => setCode(value || '')}
          theme="vs-dark"
          options={{
            minimap: { enabled: false },
            fontSize: 14,
            lineNumbers: 'on',
            readOnly: !block.editable,
          }}
        />
      </div>

      {/* Controls */}
      <div className="flex gap-3">
        <button
          onClick={runCode}
          disabled={isRunning}
          className="flex items-center gap-2 rounded-lg bg-green-600 px-4 py-2 font-semibold text-white transition-colors hover:bg-green-700 disabled:opacity-50"
        >
          {isRunning ? (
            <>
              <Loader2 className="h-4 w-4 animate-spin" />
              Running...
            </>
          ) : (
            <>
              <Play className="h-4 w-4" />
              Run Code
            </>
          )}
        </button>

        <button
          onClick={resetCode}
          className="flex items-center gap-2 rounded-lg border border-gray-300 px-4 py-2 font-semibold text-gray-700 transition-colors hover:bg-gray-50"
        >
          <RotateCcw className="h-4 w-4" />
          Reset
        </button>

        {hasRun && (
          <div className="ml-auto flex items-center gap-2 text-green-600">
            <CheckCircle className="h-5 w-5" />
            <span className="font-semibold">Executed</span>
          </div>
        )}
      </div>

      {/* Output */}
      {output && (
        <div className="rounded-lg border border-gray-300 bg-gray-50 p-4">
          <div className="mb-2 flex items-center gap-2 text-sm font-semibold text-gray-700">
            <CheckCircle className="h-4 w-4 text-green-600" />
            Output
          </div>
          <pre className="whitespace-pre-wrap font-mono text-sm text-gray-900">
            {output}
          </pre>
        </div>
      )}

      {/* Error */}
      {error && (
        <div className="rounded-lg border border-red-300 bg-red-50 p-4">
          <div className="mb-2 flex items-center gap-2 text-sm font-semibold text-red-700">
            <AlertCircle className="h-4 w-4" />
            Error
          </div>
          <pre className="whitespace-pre-wrap font-mono text-sm text-red-900">
            {error}
          </pre>
        </div>
      )}

      {/* Plots */}
      {plots.length > 0 && (
        <div className="space-y-4">
          <div className="text-sm font-semibold text-gray-700">Visualizations</div>
          {plots.map((plot, index) => (
            <img
              key={index}
              src={plot}
              alt={`Plot ${index + 1}`}
              className="w-full rounded-lg border border-gray-300"
            />
          ))}
        </div>
      )}
    </div>
  )
}
