import { randomUUID } from 'node:crypto'

// A redacted question can change the meaning of a decision. If it doesn't fit
// the small card intact, delegate it (including all labels) to dsh instead.
function fits(value, limit) {
  return typeof value === 'string' && value === value.trim() && value.length > 0 && value.length <= limit
    && !/[\p{Cc}\p{Cf}\p{Zl}\p{Zp}<>`@=\\]|:\/\/|(?:^|\s)\/\S|[a-z0-9_-]{24}|api[ _-]?key|access[ _-]?token|secret|password|bearer|密码|密钥|令牌/iu.test(value)
}

export function choiceFor(request) {
  const items = request.questions
  if (request.timeout || request.wait?.timed || !Array.isArray(items) || items.length !== 1) return null
  const q = items[0]
  if (!q?.id || q.intent || q.detail || q.multiSelect || !fits(q.question, 64)) return null
  if (q.header && !fits(q.header, 16)) return null
  const summary = q.header ? `${q.header} · ${q.question}` : q.question
  if (!fits(summary, 64)) return null
  if (!Array.isArray(q.options) || q.options.length < 2 || q.options.length > 3) return null
  if (!q.options.every(option => !option?.description && fits(option?.label, 16))) return null
  const options = q.options.map(({ label }, index) => ({ id: `o${index + 1}`, label }))
  if (new Set(options.map(option => option.label)).size !== options.length) return null
  return { summary, options }
}

export function permissionFor(config, toolName) {
  // Only trusted display text from an administrator; never pass tool arguments,
  // raw reasons, message content, or permission text controlled by the model.
  if (typeof toolName !== 'string' || !Object.hasOwn(config.permissions ?? {}, toolName)) return null
  const rule = config.permissions[toolName]
  if (!['low', 'medium'].includes(rule?.risk) || !fits(rule.summary, 56)) return null
  return {
    risk: rule.risk, summary: rule.summary,
    options: [{ id: 'reject', label: '拒绝' }, { id: 'approve', label: '仅允许一次' }]
  }
}

export class Prompts {
  #open = new Map()
  #send
  #ttl

  constructor(send, timeoutSeconds = 120) {
    this.#send = send
    this.#ttl = Number.isFinite(timeoutSeconds) ? Math.max(15, Math.min(300, timeoutSeconds)) * 1000 : 120_000
  }

  // This method gives callers a handle before any await. Requests are admitted
  // once; duplicate or late messages cannot resolve another session or question.
  ask(sid, kind, details, signal, id = randomUUID()) {
    const deadline = Date.now() + this.#ttl
    const item = {
      request_id: id, expires_at: new Date(deadline).toISOString(),
      risk: 'unknown', ...details
    }
    const promise = new Promise(resolve => {
      const onAbort = () => finish(null)
      const timer = setTimeout(onAbort, this.#ttl)
      timer.unref()
      const finish = response => {
        if (!this.#open.delete(id)) return
        clearTimeout(timer)
        signal?.removeEventListener('abort', onAbort)
        resolve(response)
      }
      this.#open.set(id, { sid, deadline, kind, item, finish })
      signal?.addEventListener('abort', onAbort, { once: true })
      const type = kind === 'approval' ? 'approval.requested' : 'input.requested'
      if (signal?.aborted || !this.#send(sid, type, { [kind]: item })) onAbort()
    })
    return { id, promise }
  }

  receive(message) {
    const rec = this.#open.get(message?.request_id)
    if (!rec || rec.sid !== message.session?.session_id || rec.item.requires_host_confirmation) return
    if (message.schema_version !== 'pet.commands.v1') return
    if (Date.now() >= rec.deadline) return rec.finish(null)
    if (message.command !== rec.kind + '.respond') return
    const id = rec.kind === 'approval' ? message.decision : message.option_id
    const option = rec.item.options.find(o => o.id === id)
    if (option) rec.finish(option)
    else if (message.decision === 'cancel') rec.finish(null)
  }

  cancel(id) { this.#open.get(id)?.finish(null) }

  clear(sid) {
    for (const rec of this.#open.values()) if (!sid || rec.sid === sid) rec.finish(null)
  }
}
