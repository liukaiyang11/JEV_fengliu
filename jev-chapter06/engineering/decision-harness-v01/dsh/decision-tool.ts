// Prototype: compile against installed DSH before loading.
import type { Context } from '@deepseek-ai/cordis'
import { defineTool } from '@deepseek-ai/dsh-tools'
export const name = 'decision-lab-tool'
export const inject = ['tools']
export function apply(ctx: Context) {
  ctx.tools.register(defineTool({
    name: 'geo_review_lab',
    description: 'Run a simulated GEO review. Not a factual check or publication approval.',
    parameters: {
      article: {type: 'string', required: true, description: 'Article text'},
      keyword: {type: 'string', required: true, description: 'Target keyword'},
    },
    output: {schema: {type: 'string'}, render: (_args, value) => [{type: 'text', text: value}]},
    async execute(args) {
      const response = await fetch('http://127.0.0.1:8088/geo/review', {
        method: 'POST', headers: {'Content-Type': 'application/json'},
        signal: AbortSignal.timeout(5000), body: JSON.stringify(args),
      })
      if (!response.ok) throw new Error(`Decision gateway HTTP ${response.status}`)
      return JSON.stringify(await response.json())
    },
  }))
}
