'use client'

import { useState } from 'react'
import { Play, Sliders, TrendingUp } from 'lucide-react'
import CodeBlock from './CodeBlock'

interface Parameter {
  name: string
  label: string
  type: string
  min_value?: number
  max_value?: number
  step?: number
  default: any
  options?: string[]
}

interface ExperimentBlockProps {
  block: {
    id: string
    title?: string
    code?: string
    parameters?: Parameter[]
  }
  lessonId: string
  onComplete: () => void
}

export default function ExperimentBlock({
  block,
  lessonId,
  onComplete,
}: ExperimentBlockProps) {
  const [params, setParams] = useState<Record<string, any>>(() => {
    const initialParams: Record<string, any> = {}
    block.parameters?.forEach((param) => {
      initialParams[param.name] = param.default
    })
    return initialParams
  })

  const updateParameter = (name: string, value: any) => {
    setParams((prev) => ({ ...prev, [name]: value }))
  }

  // Inject parameters into code
  const codeWithParams = block.code
    ? Object.entries(params).reduce((code, [key, value]) => {
        const regex = new RegExp(`${key}\\s*=\\s*[^\\n]+`, 'g')
        return code.replace(regex, `${key} = ${JSON.stringify(value)}`)
      }, block.code)
    : ''

  return (
    <div className="space-y-6">
      <div className="flex items-start gap-3">
        <Sliders className="mt-1 h-6 w-6 flex-shrink-0 text-purple-600" />
        <div>
          <h2 className="text-2xl font-bold text-gray-900">
            {block.title || 'Interactive Experiment'}
          </h2>
          <p className="mt-1 text-gray-600">
            Adjust parameters and see how they affect the results
          </p>
        </div>
      </div>

      {/* Parameter Controls */}
      {block.parameters && block.parameters.length > 0 && (
        <div className="rounded-lg border border-purple-200 bg-purple-50 p-6">
          <h3 className="mb-4 flex items-center gap-2 font-semibold text-gray-900">
            <TrendingUp className="h-5 w-5 text-purple-600" />
            Parameters
          </h3>

          <div className="grid gap-6 md:grid-cols-2">
            {block.parameters.map((param) => (
              <div key={param.name}>
                <label className="mb-2 block text-sm font-semibold text-gray-700">
                  {param.label}
                </label>

                {param.type === 'slider' && (
                  <div className="space-y-2">
                    <input
                      type="range"
                      min={param.min_value}
                      max={param.max_value}
                      step={param.step}
                      value={params[param.name]}
                      onChange={(e) =>
                        updateParameter(param.name, parseFloat(e.target.value))
                      }
                      className="w-full"
                    />
                    <div className="flex justify-between text-sm">
                      <span className="text-gray-500">{param.min_value}</span>
                      <span className="font-semibold text-purple-700">
                        {params[param.name]}
                      </span>
                      <span className="text-gray-500">{param.max_value}</span>
                    </div>
                  </div>
                )}

                {param.type === 'select' && param.options && (
                  <select
                    value={params[param.name]}
                    onChange={(e) => updateParameter(param.name, e.target.value)}
                    className="w-full rounded-lg border border-gray-300 px-3 py-2"
                  >
                    {param.options.map((option) => (
                      <option key={option} value={option}>
                        {option}
                      </option>
                    ))}
                  </select>
                )}

                {param.type === 'checkbox' && (
                  <label className="flex items-center gap-2">
                    <input
                      type="checkbox"
                      checked={params[param.name]}
                      onChange={(e) =>
                        updateParameter(param.name, e.target.checked)
                      }
                      className="h-4 w-4 rounded border-gray-300"
                    />
                    <span className="text-sm text-gray-700">
                      Enable {param.label}
                    </span>
                  </label>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Code Execution */}
      <CodeBlock
        block={{
          ...block,
          code: codeWithParams,
        }}
        lessonId={lessonId}
        onComplete={onComplete}
      />
    </div>
  )
}
