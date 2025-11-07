import { useEffect, useMemo, useRef, useState, type ReactNode } from 'react'
import { useMutation, useQuery } from '@tanstack/react-query'
import Alert from '../components/ui/alert'
import Skeleton from '../components/ui/skeleton'
import { chat, getBudgets } from '../api/ai'
import { useNavigate } from 'react-router-dom'
import { queryClient } from '../lib/queryClient'
import { listTasks } from '../api/crm'

type ChatHistoryItem = {
  message: string
  timestamp?: number
  response_at?: number
  response?: {
    answer: string
    mode_used: 'standard' | 'premium'
    tools_used?: string[]
    cost_estimate_clp?: number
    cached?: boolean
    explanation?: string
  }
}

export default function ChatPro() {
  const navigate = useNavigate()
  const [message, setMessage] = useState('')
  const [wantPremium, setWantPremium] = useState(false)
  const [projectIdInput, setProjectIdInput] = useState('')
  const [selectedProjectId, setSelectedProjectId] = useState('')
  const [recentProjectIds, setRecentProjectIds] = useState<string[]>([])
  const [history, setHistory] = useState<ChatHistoryItem[]>([])
  const [lastPayload, setLastPayload] = useState<any>(null)

  const budgets = useQuery({ queryKey: ['budgets'], queryFn: getBudgets })
  const premiumDisabled = !!budgets.data && (budgets.data.user_day.over_limit || budgets.data.company_month.over_limit)

  const chatMutation = useMutation({
    mutationFn: (payload: any) => chat(payload),
    onSuccess: (data) => {
      // Adjuntar la respuesta al último mensaje del usuario.
      setHistory((h) => {
        const next = [...h]
        if (next.length > 0) {
          const lastIdx = next.length - 1
          next[lastIdx] = { ...next[lastIdx], response: data, response_at: Date.now() }
        } else {
          // Fallback por seguridad (no debería ocurrir porque agregamos el mensaje al enviar)
          next.push({ message, timestamp: Date.now(), response: data, response_at: Date.now() })
        }
        return next.slice(0, 20)
      })
      const pid = (selectedProjectId || projectIdInput).trim()
      if (pid) {
        setRecentProjectIds((prev) => {
          const next = [pid, ...prev.filter((p) => p !== pid)]
          return next.slice(0, 6)
        })
      }
    },
    onError: (err: any) => {
      // Si el servidor respondió 5xx o la red falló, adjuntar una respuesta amistosa
      const friendly = (err?.friendlyMessage as string) || 'Servicio temporalmente no disponible — usando respuesta alternativa.'
      const fallback = {
        answer: `[Modo standard] ${friendly}`,
        mode_used: 'standard' as const,
        tools_used: [],
        cost_estimate_clp: 0,
        cached: false,
        explanation: 'Fallback local en frontend por error de red/servidor.'
      }
      setHistory((h) => {
        const next = [...h]
        if (next.length > 0) {
          const lastIdx = next.length - 1
          // Solo adjuntar si aún no hay respuesta
          if (!next[lastIdx].response) {
            next[lastIdx] = { ...next[lastIdx], response: fallback, response_at: Date.now() }
          }
        } else {
          next.push({ message, timestamp: Date.now(), response: fallback, response_at: Date.now() })
        }
        return next.slice(0, 20)
      })
    },
  })

  const controlsDisabled = chatMutation.isPending
  const showSkeleton = chatMutation.isPending

  const hints = useMemo(() => {
    const text = message.toLowerCase()
    return {
      calendar: /\b(meeting|reunión|calendario)\b/.test(text),
      drive: /\b(brief|doc|archivo)\b/.test(text),
      crm: /\b(cliente|lead)\b/.test(text),
    }
  }, [message])

  const send = () => {
    const pid = (selectedProjectId || projectIdInput).trim()
    const payload = {
      message,
      want_premium: wantPremium,
      project_id: pid || undefined,
    }
    setLastPayload(payload)
    // Agregar el mensaje del usuario inmediatamente con timestamp
    setHistory((h) => ([...h, { message, timestamp: Date.now() }]).slice(0, 20))
    // Limpiar el campo de texto para mejorar la UX
    setMessage('')
    chatMutation.mutate(payload)
  }

  const repeat = () => {
    if (lastPayload) chatMutation.mutate(lastPayload)
  }

  const onTextareaKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) {
      e.preventDefault()
      send()
    }
    if (e.key === 'Escape') {
      setMessage('')
    }
  }

  useEffect(() => {
    // No forzamos el toggle; el orquestador decidirá y explicará si se aplica standard.
  }, [])

  const quickSet = (text: string) => setMessage(text)
  const clearAll = () => { setMessage(''); setLastPayload(null); }
  const clearHistory = () => setHistory([])
  const copyAnswer = async () => {
    const txt = chatMutation.data?.answer
    if (txt) {
      try { await navigator.clipboard.writeText(txt) } catch (_) {}
    }
  }

  const fmtTime = (t?: number) => (t ? new Date(t).toLocaleTimeString('es-CL', { hour: '2-digit', minute: '2-digit' }) : '')

  const MessageBubble = ({ role, text, meta, time, avatar }: { role: 'user' | 'assistant'; text: string; meta?: ReactNode; time?: number; avatar?: string }) => (
    <div className={`flex ${role === 'user' ? 'justify-end' : 'justify-start'} w-full items-start gap-2`}>
      {role === 'assistant' && (
        <div className="shrink-0 w-8 h-8 rounded-full bg-gray-200 text-gray-700 grid place-items-center text-xs" aria-hidden>
          {avatar || 'IA'}
        </div>
      )}
      <div className={`max-w-2xl ${role === 'user' ? 'bg-[#DBE64C] text-[#001F3F]' : 'bg-white text-gray-900'} rounded-2xl px-4 py-3 shadow border ${role === 'assistant' ? 'border-gray-200' : 'border-transparent'}`}>
        <div className="text-sm whitespace-pre-wrap">{text}</div>
        <div className="mt-2 flex items-center gap-3">
          {time && <span className="text-[11px] text-gray-500">{fmtTime(time)}</span>}
          {meta && <div className="text-xs text-gray-600">{meta}</div>}
        </div>
      </div>
      {role === 'user' && (
        <div className="shrink-0 w-8 h-8 rounded-full bg-[#DBE64C] text-[#001F3F] grid place-items-center text-xs" aria-hidden>
          Tú
        </div>
      )}
    </div>
  )

  const bottomRef = useRef<HTMLDivElement | null>(null)

  useEffect(() => {
    // Autoscroll al último mensaje
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [history, chatMutation.isPending])

  return (
    <div className="min-h-screen bg-gradient-to-b from-indigo-50/50 to-gray-50">
      <main className="mx-auto max-w-7xl p-6">
        {/* Header con pestañas estilo pill */}
        <div className="flex items-center justify-between mb-4">
          <nav className="flex gap-2 bg-white rounded-full shadow px-2 py-1">
            <button className="px-3 py-1.5 text-sm rounded-full bg-gray-900 text-white">Chat</button>
            <button className="px-3 py-1.5 text-sm rounded-full hover:bg-gray-100">Contacts</button>
            <button className="px-3 py-1.5 text-sm rounded-full hover:bg-gray-100">Templates</button>
            <button className="px-3 py-1.5 text-sm rounded-full hover:bg-gray-100">My Projects</button>
          </nav>
          <div className="hidden md:flex items-center gap-3">
            {budgets.error && <Alert variant="destructive">Error cargando límites</Alert>}
            {premiumDisabled && (
              <Alert variant="info">Se superó el límite — se forzará standard</Alert>
            )}
          </div>
        </div>

        {/* Layout de 3 columnas */}
        <div className="grid grid-cols-12 gap-4">
          {/* Lista de conversaciones */}
          <aside className="col-span-12 md:col-span-3">
            <div className="bg-white rounded-xl shadow p-3">
              <div className="flex items-center gap-2 mb-2">
                <input className="w-full border rounded-lg px-3 py-2 text-sm" placeholder="Buscar" aria-label="Buscar conversaciones" />
              </div>
              <div className="space-y-2 max-h-[60vh] overflow-auto pr-1">
                {history.length === 0 ? (
                  <div className="text-sm text-gray-500">Aún no hay conversaciones</div>
                ) : (
                  history.map((h, i) => (
                    <button key={i} className="w-full text-left p-2 rounded-lg hover:bg-gray-50 border">
                      <div className="flex items-center justify-between">
                        <span className="text-sm font-medium truncate">{h.message}</span>
                        <span className="text-xs text-gray-500">{fmtTime(h.timestamp)}</span>
                      </div>
                      {h.response && (
                        <div className="mt-1 text-xs text-gray-600 truncate">{h.response.answer}</div>
                      )}
                    </button>
                  ))
                )}
              </div>
            </div>
          </aside>

          {/* Área de chat principal */}
          <section className="col-span-12 md:col-span-6">
            <div className="bg-white rounded-xl shadow p-4" aria-label="Chat IA Pro">
            {/* Conversación tipo chat (burbujas) */}
            <div className="min-h-[40vh] mb-1 flex flex-col space-y-4 pb-28">
            {history.length === 0 ? (
              <div className="flex-1 flex items-center justify-center">
                <div className="text-center">
                  <h2 className="text-lg font-semibold">Bienvenido</h2>
                  <p className="text-sm text-gray-600 mt-1">Elige un inicio rápido o escribe tu mensaje.</p>
                  <div className="mt-4 grid grid-cols-2 md:grid-cols-4 gap-2">
                    <button className="rounded-xl border bg-gray-50 p-3 text-sm hover:bg-gray-100" onClick={() => quickSet('Dame un resumen operativo de hoy.')}>Resumen de hoy</button>
                    <button className="rounded-xl border bg-gray-50 p-3 text-sm hover:bg-gray-100" onClick={() => quickSet('Plan semanal de tareas clave del proyecto.')}>Plan semanal</button>
                    <button className="rounded-xl border bg-gray-50 p-3 text-sm hover:bg-gray-100" onClick={() => quickSet('Busca hilos de Gmail relacionados a facturas del mes.')}>Gmail · facturas</button>
                    <button className="rounded-xl border bg-gray-50 p-3 text-sm hover:bg-gray-100" onClick={() => quickSet('Agenda una reunión para hoy a las 16:00.')}>Calendar · reunión</button>
                  </div>
                </div>
              </div>
            ) : (
              <>
                {history.map((h, i) => (
                  <div key={i} className="space-y-2">
                    <MessageBubble role="user" text={h.message} time={h.timestamp} avatar="Tú" />
                    {h.response && (
                      <>
                        <MessageBubble role="assistant" text={h.response.answer} time={h.response_at} avatar="IA" />
                        <details className="ml-0 md:ml-4 text-xs text-gray-600">
                          <summary className="cursor-pointer">Detalles técnicos</summary>
                          <div className="mt-1 flex items-center gap-2">
                            <span className={`inline-block px-2 py-0.5 rounded text-xs ${h.response.mode_used === 'premium' ? 'bg-purple-100 text-purple-700' : 'bg-gray-100 text-gray-700'}`}>{h.response.mode_used}</span>
                            <span className={`inline-block px-2 py-0.5 rounded text-xs ${h.response.cached ? 'bg-blue-100 text-blue-700' : 'bg-gray-100 text-gray-700'}`}>{h.response.cached ? 'cached' : 'no-cache'}</span>
                            <span className="text-xs text-gray-600">CLP: <span className="font-mono">{(h.response.cost_estimate_clp ?? 0).toLocaleString('es-CL')}</span></span>
                          </div>
                        </details>
                      </>
                    )}
                  </div>
                ))}
                {showSkeleton && (
                  <div className="space-y-2">
                    <MessageBubble role="assistant" text="Escribiendo…" avatar="IA" />
                  </div>
                )}
                {chatMutation.error && <p className="text-red-600" role="alert">Se aplicó respuesta alternativa por indisponibilidad</p>}
                <div ref={bottomRef} className="h-px" />
              </>
            )}
          </div>
              {/* Barra de entrada inferior (limitada al contenedor del chat) */}
              <div className="sticky bottom-0 z-30">
                <div className="mx-auto max-w-3xl border-t bg-white/95 backdrop-blur p-3 rounded-t-lg">
                  <label className="text-xs text-gray-600">Mensaje</label>
                  <div className="mt-1 flex items-end gap-2">
                    <textarea
                      className="border rounded-lg p-2 w-full min-h-12 focus:outline-none focus:ring-2 focus:ring-blue-500"
                      rows={2}
                      value={message}
                      onChange={(e) => setMessage(e.target.value)}
                      onKeyDown={onTextareaKeyDown}
                      aria-label="Mensaje de chat"
                      disabled={controlsDisabled}
                      aria-busy={controlsDisabled}
                    />
                    <div className="flex flex-col gap-2 shrink-0">
                      <button
                        className="bg-blue-600 text-white px-3 py-2 rounded-lg hover:bg-blue-700 disabled:opacity-50"
                        onClick={send}
                        disabled={controlsDisabled || !message.trim()}
                        aria-label="Enviar"
                      >{chatMutation.isPending ? 'Enviando…' : 'Enviar'}</button>
                      <button
                        className="bg-gray-800 text-white px-3 py-2 rounded-lg hover:bg-gray-900 disabled:opacity-50"
                        onClick={repeat}
                        disabled={controlsDisabled || !lastPayload}
                        aria-label="Regenerar"
                      >Regenerar</button>
                    </div>
                  </div>
                  <div className="mt-2 flex flex-wrap items-center gap-2">
                    <button className="px-2 py-1 rounded border text-xs hover:bg-gray-50" onClick={clearAll} aria-label="Limpiar">Limpiar</button>
                    <button className="px-2 py-1 rounded border text-xs hover:bg-gray-50" onClick={clearHistory} aria-label="Nueva conversación">Nueva conversación</button>
                    {chatMutation.data?.answer && (
                      <button className="px-2 py-1 rounded border text-xs hover:bg-gray-50" onClick={copyAnswer} aria-label="Copiar respuesta">Copiar</button>
                    )}
                    {(hints.calendar || hints.drive || hints.crm) && (
                      <span className="text-xs text-gray-600">Sugerencias rápidas:</span>
                    )}
                    {hints.calendar && (
                      <button className="px-2 py-1 rounded border text-xs hover:bg-gray-50" onClick={() => navigate('/signals/calendar')} aria-label="Abrir Calendar">Calendar</button>
                    )}
                    {hints.drive && (
                      <button className="px-2 py-1 rounded border text-xs hover:bg-gray-50" onClick={() => navigate('/signals/drive')} aria-label="Abrir Drive">Drive</button>
                    )}
                    {hints.crm && (
                      <button
                        className="px-2 py-1 rounded border text-xs hover:bg-gray-50"
                        onClick={async () => {
                          const pid = (selectedProjectId || projectIdInput).trim()
                          if (pid) {
                            await queryClient.prefetchQuery({ queryKey: ['crm', 'tasks', pid], queryFn: () => listTasks(pid) })
                            navigate(`/crm/tasks?project=${encodeURIComponent(pid)}`)
                          } else {
                            navigate('/crm/tasks')
                          }
                        }}
                        aria-label="Abrir CRM"
                      >CRM</button>
                    )}
                    <details className="ml-auto text-xs">
                      <summary className="cursor-pointer px-2 py-1 rounded border hover:bg-gray-50">Opciones</summary>
                      <div className="mt-2 grid grid-cols-2 gap-2">
                        {recentProjectIds.length > 0 && (
                          <select
                            className="border rounded p-2 w-full"
                            value={selectedProjectId}
                            onChange={(e) => setSelectedProjectId(e.target.value)}
                            disabled={controlsDisabled}
                          >
                            <option value="">— seleccionar —</option>
                            {recentProjectIds.map((pid) => (
                              <option key={pid} value={pid}>{pid}</option>
                            ))}
                          </select>
                        )}
                        <input
                          className="border rounded p-2 w-full"
                          placeholder="project_id"
                          value={projectIdInput}
                          onChange={(e) => setProjectIdInput(e.target.value)}
                          disabled={controlsDisabled}
                          aria-label="project_id"
                        />
                        <label className="flex items-center gap-2">
                          <input id="wantPremium" type="checkbox" checked={wantPremium} disabled={controlsDisabled} onChange={(e) => setWantPremium(e.target.checked)} aria-label="Quiero premium" />
                          <span title={premiumDisabled ? 'Límite superado; se forzará standard' : undefined}>Quiero premium</span>
                        </label>
                      </div>
                    </details>
                  </div>
                </div>
              </div>
            </div>
          </section>
          

          {/* Panel de historial lateral */}
          <aside className="col-span-12 md:col-span-3">
            <div className="space-y-4">
              <div className="bg-white rounded-xl shadow p-4">
                <div className="font-medium mb-2">Historial</div>
                {history.length === 0 ? (
                  <p className="text-sm text-gray-600">Aún no hay preguntas.</p>
                ) : (
                  <ul className="max-h-80 overflow-auto divide-y">
                    {history.map((h, i) => (
                      <li key={i} className="py-2">
                        <div className="text-sm text-gray-800">{h.message}</div>
                        {h.timestamp && (
                          <div className="text-xs text-gray-500 mt-0.5">
                            {new Date(h.timestamp).toLocaleString()}
                          </div>
                        )}
                      </li>
                    ))}
                  </ul>
                )}
                <div className="mt-3 flex gap-2">
                  <button
                    className="px-2 py-1 rounded border text-xs hover:bg-gray-50"
                    onClick={clearHistory}
                    aria-label="Borrar historial"
                  >
                    Borrar historial
                  </button>
                </div>
              </div>
            </div>
          </aside>
        </div>
        
      </main>
    </div>
  )
}