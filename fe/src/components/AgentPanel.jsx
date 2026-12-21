import { ListChecks } from 'lucide-react'
import { NODE_LABELS } from '../agentLabels'
import { FormChecklist } from './FormChecklist'
import '../agent.css'

/** Phần agent dưới câu trả lời (E1): biểu mẫu tìm thấy, các bước đã chạy, model trả lời. */
export function AgentPanel({ agent, isLast }) {
  if (!agent) return null
  return (
    <div className="agent-panel">
      {agent.form && <FormChecklist form={agent.form} autoOpen={isLast} />}
      {agent.steps?.length > 0 && <StepList steps={agent.steps} />}
      {agent.model && <span className="agent-model">Model trả lời: {agent.model}</span>}
    </div>
  )
}

function StepList({ steps }) {
  return (
    <details className="agent-steps">
      <summary><ListChecks size={13} /> Các bước agent đã làm ({steps.length})</summary>
      <ol>
        {steps.map((s, i) => (
          <li key={i}>
            <b>{NODE_LABELS[s.node] || s.node}</b>
            {s.detail ? `: ${s.detail}` : ''}
            {s.latency_s ? ` (${s.latency_s} giây)` : ''}
          </li>
        ))}
      </ol>
    </details>
  )
}
