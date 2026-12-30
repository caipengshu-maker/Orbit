import { normalizeDshEvent, makeResponse } from './pet-bridge.mjs'

const states = {
  'session.started': 'idle', 'agent.thinking': 'thinking', 'run.started': 'working',
  'tool.started': 'tool_running', 'tool.progress': 'tool_running', 'tool.finished': 'working',
  'run.succeeded': 'success', 'run.failed': 'failed', 'session.sleep': 'sleep'
}
const running = new Set(['working', 'tool_running', 'thinking'])
export const shots = { approved: 1200, success: 1800, failed: 1900 }
const keyOf = (sid, id) => JSON.stringify([sid, id])

// Limit retained history, but never evict an outstanding request to make room.
function remember(map, key, value = true) {
  map.delete(key)
  map.set(key, value)
  if (map.size > 2048) map.delete(map.keys().next().value)
}

export class PetStateMachine {
  constructor(clock = Date.now) {
    this.clock = clock
    this.sessions = new Map()
    this.requests = new Map()
    this.seen = new Map()
    this.closed = new Map()
    this.lastSeq = new Map()
    this.online = true
    this.started = clock()
    this.revision = 0
  }

  #close(key) {
    this.requests.delete(key)
    remember(this.closed, key)
  }

  #advance(now) {
    for (const [key, q] of this.requests) if (q.deadline <= now) this.#close(key)
    for (const s of this.sessions.values()) {
      if (shots[s.state] && now >= s.until) {
        s.state = s.next
        s.changed = s.until
      }
    }
    if (this.sessions.size > 128) {
      const pending = new Set([...this.requests.values()].map(q => q.sid))
      for (const [sid, s] of this.sessions) {
        if (s.state === 'idle' && !pending.has(sid)) this.sessions.delete(sid)
        if (this.sessions.size <= 128) break
      }
    }
  }

  ingest(raw) {
    const e = normalizeDshEvent(raw), now = this.clock()
    if (!e || this.seen.has(e.id)) return false
    this.#advance(now)
    const { type, sid, prompt: q } = e
    const s = this.sessions.get(sid) ?? { sid, seq: -1, state: 'idle', start: now, changed: now, order: 0 }
    if (e.seq <= Math.max(s.seq, this.lastSeq.get(sid) ?? -1)) return false
    if (type === 'connection.changed') {
      // The transport uses a stable session id. Keep its watermark over reconnects.
      remember(this.lastSeq, sid, e.seq)
      remember(this.seen, e.id)
      if (this.online !== e.online) {
        this.online = e.online
        for (const key of this.requests.keys()) this.#close(key)
        this.sessions.clear()
        this.started = now
      }
      return true
    }
    if (!this.online) return false

    let target = states[type]
    if (q) {
      const key = keyOf(sid, q.requestId)
      if (q.deadline <= now || this.requests.has(key) || this.closed.has(key)) return false
      this.requests.set(key, q)
    } else if (e.requestId) {
      const key = keyOf(sid, e.requestId), old = this.requests.get(key)
      if (!old || old.approval !== (type === 'approval.resolved')) return false
      this.#close(key)
      target = old.approval ? (e.approved ? 'approved' : 'idle') : 'working'
    } else if (!target) return false

    remember(this.seen, e.id)
    remember(this.lastSeq, sid, e.seq)
    s.seq = e.seq
    this.sessions.set(sid, s)
    if (q) return true
    if (type.startsWith('run.')) {
      if (type === 'run.started') s.start = now
      for (const [key, entry] of this.requests) if (entry.sid === sid) this.#close(key)
    }
    s.order = ++this.revision
    if (s.state === 'approved' && running.has(target) && type !== 'run.started') {
      s.next = target
      return true
    }
    if (s.state !== target || shots[target]) {
      s.state = target
      s.changed = now
      s.next = target === 'approved' ? 'working' : 'idle'
      s.until = now + (shots[target] ?? 0)
      s.shotId = s.order
    }
    return true
  }

  snapshot() {
    const now = this.clock()
    this.#advance(now)
    const pending = [...this.requests.values()]
    // Keep interactive cards ahead of passive notices. Preserve identity across refreshes.
    const prompt = pending.find(q => !q.hostOnly && !q.sent) ?? pending[0]
    let best = null, priority = -1, active = 0
    for (const s of this.sessions.values()) {
      if (running.has(s.state)) active++
      const rank = shots[s.state] ? 3 : running.has(s.state) ? 2 : s.state === 'sleep' ? 1 : 0
      if (rank > priority || (rank === priority && s.order > best.order)) {
        best = s
        priority = rank
      }
    }
    const state = !this.online ? 'offline' : prompt
      ? (prompt.approval ? 'requesting_approval' : 'waiting_for_input') : (best?.state ?? 'idle')
    return {
      state, prompt, count: pending.length, active, start: best?.start ?? now, changed: best?.changed ?? this.started,
      token: prompt ? keyOf(prompt.sid, prompt.requestId) : shots[state] ? state + ':' + best.shotId : state
    }
  }

  respond(q, id) {
    const now = this.clock()
    this.#advance(now)
    if (!q || this.requests.get(keyOf(q.sid, q.requestId)) !== q) return null
    const command = makeResponse(q, id, now)
    if (command) q.sent = true
    return command
  }
}
