import { randomUUID } from 'node:crypto'
import { Desktop } from './desktop.mjs'
import { Prompts, choiceFor, permissionFor } from './prompts.mjs'

export const name = 'orbit-companion'

const stateByEvent = new Map([
  ['turn/start', 'run.started'], ['step/start', 'agent.thinking'],
  ['tool/call', 'tool.started'], ['tool/result', 'tool.finished']
])

const decisionByOutcome = { 'allowed-once': 'approve', rejected: 'reject' }

/** Cordis entry point. Does not require a second installation of the host SDK. */
export function apply(ctx, config = {}) {
  const desktop = new Desktop()
  const close = attach(ctx, desktop, config)
  ctx.effect(() => close, 'orbit.companion')
  desktop.on('unavailable', () => ctx.logger?.warn?.('Orbit unavailable; decisions stay in dsh.'))
  desktop.start()
}

/** Separate transport from host hooks so a published bundle can be tested without a GPU. */
export function attach(ctx, desktop, config = {}) {
  let seq = 0
  let closed = false
  const last = new Map()
  const audits = new Map()
  const questions = new Map()
  const send = (session_id, type, payload = {}) => !closed && desktop.send({
    schema_version: 'pet.events.v1', event_id: randomUUID(), sequence: ++seq, type,
    emitted_at: new Date().toISOString(), session: { session_id }, payload
  })
  const prompts = new Prompts(send, config.timeoutSeconds)
  const endSession = sid => {
    prompts.clear(sid)
    audits.delete(sid)
    for (const [id, session] of questions) if (sid === session) questions.delete(id)
  }
  const ready = () => {
    if (!last.size) send('orbit', 'session.started')
    else for (const [sid, state] of last) send(sid, state)
  }
  const receive = msg => prompts.receive(msg)
  const disconnect = () => prompts.clear()
  desktop.on('ready', ready)
  desktop.on('command', receive)
  desktop.on('disconnect', disconnect)

  const offEvents = ctx.on('session/event', (session, { type, data }) => {
    const sid = session?.id
    if (!sid || closed) return
    if (type === 'approval/asked' && data?.id) {
      // The answerer callback does not carry the durable audit id. Keep only
      // matching metadata locally and never forward a call id or reason.
      const records = audits.get(sid) ?? new Map()
      records.set(data.id, { toolName: data.toolName, callId: data.callId })
      audits.set(sid, records)
      return
    }
    if (type === 'approval/decided' && data?.id) {
      const records = audits.get(sid)
      const ticket = records?.get(data.id)
      records?.delete(data.id)
      if (!records?.size) audits.delete(sid)
      if (ticket?.requestId) {
        prompts.cancel(ticket.requestId)
        const decision = decisionByOutcome[data.outcome] ?? 'cancel'
        send(sid, 'approval.resolved', { request_id: ticket.requestId, decision })
      }
      return
    }
    if (type === 'approval/policy' && data?.policy === 'never') {
      for (const record of audits.get(sid)?.values() ?? []) {
        record.withdrawn = true
        if (record.requestId) prompts.cancel(record.requestId)
      }
      return
    }
    let state = stateByEvent.get(type)
    // A restarted turn can arrive without a matching end on a recovered host.
    // The renderer retires the previous card at this same boundary.
    if (type === 'turn/start') endSession(sid)
    if (type === 'turn/end') {
      endSession(sid)
      state = data?.reason?.kind === 'completed' ? 'run.succeeded' : 'run.failed'
      last.delete(sid)
    } else if (state) {
      last.set(sid, state)
      if (last.size > 128) last.delete(last.keys().next().value)
    }
    if (state) send(sid, state)
  })
  const offDisposed = ctx.on('session/disposed', session => {
    const sid = session?.id
    if (!sid) return
    endSession(sid)
    if (last.delete(sid)) send(sid, 'run.failed')
  })

  const offApproval = ctx.on('approval/request', async (req, next) => {
    const sid = req.agent?.session?.id
    if (!desktop.ready || !sid || req.signal?.aborted || closed) return next()
    const matches = [...(audits.get(sid) ?? [])].filter(([, record]) =>
      record.toolName === req.toolName && record.callId === req.callId)
    // Ambiguous concurrency, unsupported host versions, or a request predating
    // this bundle's activation all stay on the original answerer chain.
    if (matches.length !== 1 || matches[0][1].requestId) return next()
    const [auditId, record] = matches[0]
    if (record.withdrawn) return 'rejected'
    const details = permissionFor(config, req.toolName)
    record.requestId = randomUUID()
    const prompt = prompts.ask(sid, 'approval', details ?? {
      summary: '请在 dsh 中核对权限范围并处理', options: [], requires_host_confirmation: true
    }, req.signal, record.requestId)
    if (!details) return next()
    const answer = await prompt.promise
    if (req.signal?.aborted) return 'cancelled'
    if (record.withdrawn) return 'rejected'
    if (!answer || !desktop.ready || closed || audits.get(sid)?.get(auditId) !== record) return 'unavailable'
    return answer.id === 'approve' ? 'allowed-once' : 'rejected'
  }, { prepend: true })

  const offQuestions = ctx.on('user-questions/request', async (req, next) => {
    const sid = req.agent?.session?.id
    if (!desktop.ready || !sid || req.signal?.aborted || closed) return next()
    const details = config.choices === false ? null : choiceFor(req)
    const prompt = prompts.ask(sid, 'choice', details ?? {
      summary: '请在 dsh 中查看完整问题', options: [], requires_host_confirmation: true
    }, req.signal)
    questions.set(prompt.id, sid)
    let selected
    try {
      if (details) selected = await prompt.promise
      if (req.signal?.aborted || !questions.has(prompt.id)) {
        selected = undefined
        throw new Error('Orbit question was withdrawn')
      }
      if (!selected || !desktop.ready || closed) {
        selected = undefined
        return await next()
      }
      return { answers: [{ id: req.questions[0].id, selected: [selected.label] }] }
    } finally {
      questions.delete(prompt.id)
      prompts.cancel(prompt.id)
      send(sid, 'input.resolved', { request_id: prompt.id, option_id: selected?.id ?? null })
    }
  }, { prepend: true })

  return () => {
    if (closed) return
    closed = true
    offEvents()
    offDisposed()
    offApproval()
    offQuestions()
    desktop.off('ready', ready)
    desktop.off('command', receive)
    desktop.off('disconnect', disconnect)
    prompts.clear()
    audits.clear()
    questions.clear()
    desktop.close()
  }
}
