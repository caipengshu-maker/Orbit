// Presentation-only. No host object, question text, permission or command is accepted here.
// The caller owns the state machine and supplies its latest state and opaque transition token.
const BUSY = new Set(['working', 'thinking', 'tool_running'])
const ASK = new Set(['requesting_approval', 'waiting_for_input'])
const RESULT = new Set(['success', 'failed'])
const CORE = {
  idle: 5.8, working: 2.8, thinking: 3.6, tool_running: 2, waiting: 3.2,
  approval_enter: .7, approval_hold: 2.4, approved: 1.2, success: 1.8,
  failed: 1.9, offline: 4.8, sleep: 6
}
const LOOPS = new Set(['idle', ...BUSY, 'waiting', 'approval_hold', 'offline', 'sleep'])
const INPUT = new Set(['head', 'body', 'side', 'drag', 'land', 'edge'])
const EMOTION = {
  thinking: 'pensive', working: 'focused', tool_running: 'focused',
  waiting_for_input: 'curious', requesting_approval: 'alert', approved: 'warm',
  success: 'bright', failed: 'concerned', offline: 'concerned', sleep: 'drowsy'
}
const bounded = (v, fallback, min = 0, max = 1) => Number.isFinite(v) ? Math.max(min, Math.min(max, v)) : fallback
const roundedTime = now => Math.floor(now / 60000) * 60000
const empty = () => ({touches: 0, visits: 0, lastSeen: 0})
const safeId = id => typeof id === 'string' && /^[a-z0-9_-]{1,64}$/.test(id)

// This namespace is separate from visual preferences. Turning it off forgets all
// pets and persists a single opt-out bit. A blocked store falls back to this process.
export function createMemory(storage) {
  if (storage === undefined) {
    try { storage = globalThis.localStorage } catch { /* storage blocked */ }
  }
  const key = 'orbit-bond-v1', records = new Map()
  let enabled = true, revision = 0
  try {
    const saved = JSON.parse(storage?.getItem(key) ?? 'null')
    if (saved?.enabled === false) enabled = false
    if (enabled && saved?.pets && typeof saved.pets === 'object') {
      for (const [id, p] of Object.entries(saved.pets).slice(-256)) {
        if (!safeId(id)) continue
        records.set(id, {
          touches: Math.floor(bounded(p?.touches, 0, 0, 999999)),
          visits: Math.floor(bounded(p?.visits, 0, 0, 999999)),
          lastSeen: roundedTime(bounded(p?.lastSeen, 0, 0, 8640000000000000))
        })
      }
    }
  } catch { /* malformed or inaccessible: start with empty summaries */ }

  function save() {
    const data = enabled ? {enabled, pets: Object.fromEntries(records)} : {enabled}
    try { storage?.setItem(key, JSON.stringify(data)) } catch { /* volatile only */ }
  }
  return {
    get enabled() { return enabled },
    get revision() { return revision },
    read(id) { return {...(records.get(id) ?? empty())} },
    enable(value) {
      enabled = !!value
      if (!enabled) records.clear()
      revision++
      save()
    },
    reset() { records.clear(); revision++; save() },
    record(id, now, event) {
      if (!enabled || !safeId(id) || !Number.isFinite(now)) return
      const p = records.get(id) ?? empty()
      if (event === 'touch') p.touches = Math.min(999999, p.touches + 1)
      if (event === 'visit') p.visits = Math.min(999999, p.visits + 1)
      p.lastSeen = roundedTime(now)
      records.delete(id)
      records.set(id, p)
      if (records.size > 256) records.delete(records.keys().next().value)
      save()
    }
  }
}

function randomStream(seed) {
  let value = seed >>> 0 || 0x7f4a7c15
  return () => {
    value ^= value << 13
    value ^= value >>> 17
    value ^= value << 5
    return (value >>> 0) / 4294967296
  }
}

function repertoire(pack) {
  const entries = Object.keys(pack.clips ?? {}).map(k => k.replace(/^motion\./, ''))
  const byKey = new Map()
  for (const key of entries.length ? entries : Object.keys(CORE)) {
    const spec = pack.motions?.[key] ?? {}
    const group = spec.group ?? 'core'
    byKey.set(key, {
      key, group,
      ms: Math.round(1000 * bounded(spec.seconds, CORE[key] ?? 3, .05, 300)),
      loop: LOOPS.has(key) || (!(key in CORE) && spec.loop === true),
      weight: bounded(spec.weight, 1, 0, 100),
      cooldown: 1000 * bounded(spec.cooldown, 0, 0, 86400),
      interrupt: bounded(spec.interrupt, .55)
    })
  }
  return byKey
}

export class Behavior {
  constructor(pack, {
    memory = createMemory(null), clock = Date.now, seed = Math.random() * 4294967296,
    focus = false, reduced = false
  } = {}) {
    this.clock = clock
    this.random = randomStream(seed)
    this.id = pack.id
    this.memory = memory
    this.focus = !!focus
    this.reduced = !!reduced
    this.clips = repertoire(pack)
    const p = pack.personality ?? {}
    this.activity = bounded(p.activity, .5)
    this.curiosity = bounded(p.curiosity, .5)
    this.affinity = bounded(p.affinity, .5)
    this.calm = bounded(p.calm, .5)
    this.serial = 0
    this.state = 'idle'
    this.now = this.idleFrom = clock()
    this.lastTouch = this.lastEdge = this.lastSecret = -Infinity
    this.chain = 0
    this.history = new Map()
    this.recent = []
    this.syncMemory(true)
    // A cold start is visibly alive; it only greets on return after a real absence.
    if (this.returning && !this.focus && !this.reduced && this.clips.has('wake')) {
      this.play('wake', 'return', {emotion: 'warm'})
    } else if (!this.focus && !this.reduced) {
      this.play('idle', 'start', {brief: true})
    } else this.rest('start')
  }

  syncMemory(first = false) {
    this.revision = this.memory.revision
    const p = this.memory.read(this.id)
    this.returning = first && p.visits > 0 && this.now - p.lastSeen >= 4 * 3600000
    if (first) this.memory.record(this.id, this.now, 'visit')
    this.nextSave = this.now + 5 * 60000
    this.bond = Math.min(1, Math.log1p(p.touches + Math.min(30, p.visits) * .5) / 5)
  }

  advance() {
    this.now = Math.max(this.now, this.clock())
    if (this.memory.revision !== this.revision) this.syncMemory()
    if (this.now >= this.nextSave) {
      this.memory.record(this.id, this.now, 'seen')
      this.nextSave = this.now + 5 * 60000
    }
  }

  // Independent streams of motion are deliberately sparse. A long job gets
  // progressively longer rests; its host facts and elapsed time are untouched.
  interval() {
    const busy = BUSY.has(this.state)
    const age = busy ? Math.min(1, (this.now - this.busyFrom) / 300000) : 0
    const spacing = (busy ? 12000 + age * 10000 : 24000) + this.random() * (busy ? 16000 : 35000)
    return spacing * (1.05 + .44 * this.calm - .38 * this.activity - (busy ? 0 : .15 * this.bond))
  }

  // No automatic fallback to a just-used clip when all choices are cooling down.
  choose(filter, {recent = 1, strict = true} = {}) {
    const items = []
    let total = 0
    const exclude = this.recent.slice(-recent)
    for (const entry of this.clips.values()) {
      if (!filter(entry) || !entry.weight || exclude.includes(entry.key)) continue
      if (strict && (this.history.get(entry.key) ?? -Infinity) + entry.cooldown > this.now) continue
      const prior = this.recent.lastIndexOf(entry.key)
      const novelty = prior < 0 ? 1 : Math.max(.1, (this.recent.length - prior) / 8)
      total += entry.weight * novelty
      items.push([entry.key, total])
    }
    if (!total) return null
    const n = total * this.random()
    return items.find(([, threshold]) => threshold > n)?.[0] ?? null
  }

  play(key, reason, {quiet = false, hold = false, brief = false, fade = .2, emotion} = {}) {
    const clip = this.clips.get(key) ?? this.clips.get('idle')
    this.clip = clip
    this.started = this.now
    this.until = hold || (clip.loop && !brief) ? Infinity : this.now + clip.ms
    this.unlock = this.now + clip.interrupt * clip.ms
    this.previewing = reason === 'preview'
    if (!quiet && !this.previewing && !ASK.has(this.state) && !this.reduced) {
      this.history.set(clip.key, this.now)
      this.recent.push(clip.key)
      if (this.recent.length > 8) this.recent.shift()
      if (clip.group === 'secret') this.lastSecret = this.now
    }
    const intensity = .43 + .29 * this.activity + .19 * this.affinity - .14 * this.calm + .18 * this.bond
    this.frame = {
      key: clip.key, serial: ++this.serial, fade: this.reduced ? 0 : fade,
      loop: clip.loop && !brief, quiet, reason,
      emotion: emotion ?? EMOTION[this.state] ?? 'neutral',
      energy: this.reduced ? 0 : bounded(intensity * (quiet ? .37 : 1) * (this.focus ? .56 : 1), .5)
    }
    return this.frame
  }

  rest(reason = 'rest') {
    this.next = this.now + this.interval()
    let key = this.state
    if (ASK.has(key)) key = key === 'requesting_approval' ? 'approval_hold' : 'waiting'
    if (!this.clips.has(key)) key = 'idle'
    return this.play(key, reason, {quiet: true, hold: true, fade: .3})
  }

  sync(state, token = state) {
    this.advance()
    if (state === this.state && (!RESULT.has(state) && state !== 'approved' || this.token === token)) {
      this.token = token
      return this.frame
    }
    const old = this.state
    const resume = ASK.has(old) || old === 'approved'
    this.token = token
    this.state = state
    this.chain = 0
    this.dragging = false
    this.passiveSleep = false
    this.pending = null
    if (state === 'idle') this.idleFrom = this.now
    if (BUSY.has(state) && !BUSY.has(old)) this.busyFrom = this.now
    // Approval entry and hold have a deliberately matched seam. The submission
    // itself does not change the token. Only a receipt produces 'approved'.
    if (state === 'requesting_approval') {
      if (this.reduced) return this.rest('request')
      return this.play('approval_enter', 'request', {fade: .09})
    }
    if (state === 'waiting_for_input') {
      if (this.reduced || this.focus) return this.rest('question')
      return this.play('waiting', 'question', {brief: true, fade: .12})
    }
    if (state === 'approved') return this.play('approved', 'receipt', {hold: true, fade: .11})
    if (RESULT.has(state)) {
      const pool = c => c.key === state || (c.group === 'result' && c.key.startsWith(state + '_'))
      const key = this.focus || this.reduced ? state : this.choose(pool) ?? this.choose(pool, {strict: false}) ?? state
      return this.play(key, 'result', {fade: .13})
    }
    if (state === 'sleep' || state === 'offline' || this.reduced) return this.rest('host')
    if (BUSY.has(state)) {
      if (BUSY.has(old)) {
        // Tool start/finish chatter updates the badge immediately. Only a settled
        // change of role may redirect the joints, at a safe point in the action.
        this.pending = this.now + 420
        return this.frame
      }
      if (!resume && !this.focus && this.clips.has('focus')) return this.play('focus', 'focus')
      return this.work(resume ? 'resume' : 'start-work')
    }
    if (RESULT.has(old) && !this.focus && this.clips.has('settle')) {
      if (this.until > this.now) return this.frame
      return this.play('settle', 'settle')
    }
    if (old === 'sleep' && this.clips.has('wake') && !this.focus) return this.play('wake', 'wake')
    if (BUSY.has(old) && this.clips.has('settle') && !this.focus) return this.play('settle', 'settle')
    return this.rest('clear')
  }

  configure({focus = this.focus, reduced = this.reduced} = {}) {
    this.advance()
    if (this.focus === !!focus && this.reduced === !!reduced) return this.frame
    this.focus = !!focus
    this.reduced = !!reduced
    this.dragging = false
    this.pending = null
    if (this.passiveSleep) return this.nap()
    // Do not pin completion forever when the user toggles a setting during
    // a result. Under ordinary motion preserve the original finish deadline;
    // the host may have gone idle before a longer variation finishes.
    if (RESULT.has(this.state)) {
      const deadline = this.until
      const frame = this.play(this.clip.key, 'result', {quiet: true, fade: 0})
      this.until = deadline
      return frame
    }
    if (this.state === 'approved') return this.play(this.state, 'host', {hold: true})
    return this.rest('settings')
  }

  work(reason) {
    this.pending = null
    if (this.focus || this.reduced) return this.rest(reason)
    const family = this.state
    const pool = c => c.key === family || (c.group === 'work' && c.key.startsWith(family + '_'))
    const key = this.choose(pool, {recent: 2}) ?? this.choose(pool)
    return key ? this.play(key, reason, {brief: true}) : this.rest(reason)
  }

  nap() {
    this.passiveSleep = true
    return this.play('sleep', 'nap', {hold: true, quiet: true, fade: .55, emotion: 'drowsy'})
  }

  live() {
    const chance = .035 + .09 * this.curiosity + .05 * this.bond
    if (this.now - this.lastSecret > 300000 && this.now - this.idleFrom >= 100000 && this.random() < chance) {
      const egg = this.choose(c => c.group === 'secret', {recent: 3})
      if (egg) return this.play(egg, 'secret', {emotion: 'bright'})
    }
    const key = this.choose(c => c.group === 'life' || c.key === 'idle', {recent: 3})
    if (key) return this.play(key, 'life', {brief: true, emotion: this.random() < this.curiosity ? 'curious' : 'calm'})
    return this.rest()
  }

  interact(kind) {
    this.advance()
    if (!INPUT.has(kind) || this.state !== 'idle' || this.reduced || this.previewing) return this.frame
    if (kind === 'edge') {
      if (this.focus || this.dragging || this.passiveSleep || !this.frame.quiet ||
          this.now - this.lastEdge < 35000 || !this.clips.has('touch_side')) return this.frame
      this.lastEdge = this.now
      return this.play('touch_side', 'edge', {emotion: 'curious'})
    }
    if (kind === 'land') {
      if (!this.dragging) return this.frame
      this.dragging = false
      this.idleFrom = this.now
      return this.clips.has('land') ? this.play('land', 'land', {fade: .09, emotion: 'warm'}) : this.rest()
    }
    if (this.dragging) return this.frame
    this.idleFrom = this.now
    if (kind === 'drag') {
      this.dragging = true
      this.passiveSleep = false
      return this.clips.has('drag') ? this.play('drag', 'drag', {hold: true, fade: .09, emotion: 'alert'}) : this.rest()
    }
    this.memory.record(this.id, this.now, 'touch')
    this.syncMemory()
    const gap = this.now - this.lastTouch
    this.chain = gap < 720 + this.affinity * 550 ? this.chain + 1 : 1
    this.lastTouch = this.now
    if (this.passiveSleep) {
      this.passiveSleep = false
      return this.clips.has('wake') ? this.play('wake', 'wake', {emotion: 'warm'}) : this.rest()
    }
    if (this.chain >= 4 && !this.focus && this.now - this.lastSecret > 90000) {
      const egg = this.choose(c => c.group === 'secret')
      if (egg) return this.play(egg, 'secret', {emotion: 'bright'})
    }
    if (this.frame.reason === 'secret' && this.now < this.unlock) return this.frame
    const key = this.chain >= 2 && this.clips.has('touch_repeat') ? 'touch_repeat' : 'touch_' + kind
    if (this.clip.key === key && this.now < this.unlock) return this.frame
    if (!this.clips.has(key)) return this.frame
    const warm = kind === 'head' || this.chain >= 2 || this.bond + this.affinity > 1
    return this.play(key, 'touch', {fade: .1, emotion: warm ? 'warm' : 'curious'})
  }

  preview(key) {
    this.advance()
    if (this.state !== 'idle') return this.frame
    if (key == null) {
      if (!this.previewing) return this.frame
      this.idleFrom = this.now
      return this.rest('clear')
    }
    if (!this.clips.has(key)) return this.frame
    this.dragging = false
    this.passiveSleep = false
    this.idleFrom = this.now
    return this.play(key, 'preview', {emotion: EMOTION[key] ?? 'curious'})
  }

  tick({finished} = {}) {
    this.advance()
    if (this.reduced || this.dragging) return this.frame
    if (this.previewing) {
      if (this.now >= this.until) return this.rest('preview-end')
      return this.frame
    }
    if (this.state === 'requesting_approval') {
      if (this.clip.key === 'approval_enter' &&
          (finished === true || (finished !== false && this.now >= this.until) || this.now > this.until + 800)) {
        return this.play('approval_hold', 'hold', {quiet: true, hold: true, fade: 0})
      }
      return this.frame
    }
    if (this.state === 'waiting_for_input') {
      if (this.now >= this.until) return this.rest('hold')
      return this.frame
    }
    if (BUSY.has(this.state)) {
      if (this.frame.reason === 'focus') return this.now >= this.until ? this.work('engage') : this.frame
      if (this.pending && this.now >= this.pending && (this.frame.quiet || this.now >= this.unlock)) {
        this.pending = null
        if (this.clip.key !== this.state && !this.clip.key.startsWith(this.state + '_')) {
          // A busy transition is not an invitation to perform a new big gesture.
          return this.rest('switch')
        }
      }
      if (this.now >= this.until) return this.rest()
      if (!this.focus && this.frame.quiet && this.now >= this.next) return this.work('variation')
      return this.frame
    }
    if (this.state !== 'idle' || this.passiveSleep) return this.frame
    if (this.now >= this.until) {
      if (this.frame.reason === 'result' && !this.focus && this.clips.has('settle')) return this.play('settle', 'settle')
      return this.rest()
    }
    if (!this.frame.quiet) return this.frame
    if (this.now - this.idleFrom >= (10 + 6 * this.activity - 3 * this.calm) * 60000) return this.nap()
    if (!this.focus && this.now >= this.next) return this.live()
    return this.frame
  }
}
