import { useState } from 'react'
import { useMutation, useQuery } from '@tanstack/react-query'
import { chat, getBudgets } from '../api/ai'
import Alert from './ui/alert'

export default function ChatBox() {
  const [message, setMessage] = useState('')
  const [wantPremium, setWantPremium] = useState(false)
  const [projectId, setProjectId] = useState('')
  const [taskId, setTaskId] = useState('')
  const [lastPayload, setLastPayload] = useState<any>(null)

  const budgets = useQuery({ queryKey: ['budgets'], queryFn: getBudgets })
  const premiumDisabled = !!budgets.data && (budgets.data.user_day.over_limit || budgets.data.company_month.over_limit)

  const chatMutation = useMutation({
    mutationFn: (payload: any) => chat(payload),
  })

  const send = () => {
    const payload = {
      message,
      want_premium: premiumDisabled ? false : wantPremium,
      project_id: projectId || undefined,
      task_id: taskId || undefined,
    }
    setLastPayload(payload)
    chatMutation.mutate(payload)
  }

  const repeat = () => {
    if (lastPayload) chatMutation.mutate(lastPayload)
  }

  return (
    <div className="bg-white rounded shadow p-4" aria-label="Chat IA">
      <h2 className="text-lg font-semibold mb-2">Chat IA</h2>
      {budgets.isLoading && <div className="text-gray-600">Cargando límites…</div>}
      {budgets.error && <Alert variant="destructive">Error cargando límites</Alert>}
      {premiumDisabled && (
        <Alert variant="info">Se superó el límite — Premium deshabilitado</Alert>
      )}
      <div className="grid md:grid-cols-4 gap-2 items-end">
        <div className="md:col-span-2">
          <label className="text-sm">Mensaje</label>
          <textarea className="border rounded p-2 w-full" rows={3} value={message} onChange={(e) => setMessage(e.target.value)} aria-label="Mensaje de chat" />
        </div>
        <div>
          <label className="text-sm">Proyecto (opcional)</label>
          <input className="border rounded p-2 w-full" value={projectId} onChange={(e) => setProjectId(e.target.value)} aria-label="project_id" />
        </div>
        <div>
          <label className="text-sm">Tarea (opcional)</label>
          <input className="border rounded p-2 w-full" value={taskId} onChange={(e) => setTaskId(e.target.value)} aria-label="task_id" />
        </div>
        <div className="flex items-center gap-2">
          <input id="wantPremium" type="checkbox" checked={wantPremium} disabled={premiumDisabled} onChange={(e) => setWantPremium(e.target.checked)} aria-label="Quiero premium" />
          <label htmlFor="wantPremium" title={premiumDisabled ? 'Deshabilitado por límites actuales' : undefined}>Quiero premium</label>
        </div>
        <div className="flex gap-2 md:col-span-2">
          <button className="bg-blue-600 text-white px-3 py-2 rounded hover:bg-blue-700" onClick={send} aria-label="Enviar">Enviar</button>
          <button className="bg-gray-800 text-white px-3 py-2 rounded hover:bg-gray-900" onClick={repeat} aria-label="Repetir">Repetir</button>
        </div>
      </div>

      {chatMutation.isPending && <p className="text-gray-600 mt-3">Consultando…</p>}
      {chatMutation.error && <p className="text-red-600 mt-3" role="alert">Error al consultar</p>}
      {chatMutation.data && (
        <div className="mt-4">
          <p className="font-medium">Respuesta</p>
          <p className="whitespace-pre-wrap">{chatMutation.data.answer}</p>
          <div className="grid md:grid-cols-2 gap-2 mt-2 text-sm text-gray-700">
            <p>mode_used: <span className="font-mono">{chatMutation.data.mode_used}</span></p>
            <div>
              <p>tools_used:</p>
              <div className="flex flex-wrap gap-1 mt-1">
                {(chatMutation.data.tools_used || []).map((t: string, i: number) => (
                  <span key={i} className="inline-block px-2 py-0.5 rounded bg-gray-100 text-gray-700 text-xs">{t}</span>
                ))}
              </div>
            </div>
            <p>cost_estimate_clp: <span className="font-mono">{chatMutation.data.cost_estimate_clp ?? 0}</span></p>
            <p>cached: <span className="font-mono">{chatMutation.data.cached ? 'true' : 'false'}</span></p>
          </div>
          {chatMutation.data.explanation && (
            <div className="mt-2">
              <p className="font-medium">Explicación</p>
              <p>{chatMutation.data.explanation}</p>
            </div>
          )}
        </div>
      )}
    </div>
  )
}