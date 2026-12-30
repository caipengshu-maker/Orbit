// Presentation clock only. This layer never sends a command or consumes host data.
// All times at the public boundary are milliseconds, matching Behavior.clock().
const clamp = (n, lo = 0, hi = 1) => Math.max(lo, Math.min(n, hi))
const signed = n => clamp(n, -1, 1)
function ease(t, a, b) {
  const x = clamp((t - a) / (b - a))
  return x * x * (3 - 2 * x)
}
const beat = (t, a, b, c, d) => ease(t, a, b) - ease(t, c, d)
const stream = seed => {
  let x = seed >>> 0
  return () => {
    x = (Math.imul(x, 1664525) + 1013904223) >>> 0
    return x / 4294967296
  }
}
const reserved = new Set(['sleep', 'waiting', 'approval_enter', 'approval_hold', 'approved', 'offline', 'drag', 'land'])
export function authoredOnly(cue, preview = false) {
  return !cue || reserved.has(cue.key) || (cue.reason === 'preview' && !preview) ||
    cue.key.startsWith('secret_')
}

// Independent streams: moving the pointer cannot change the next blink or
// Behaviour's weighted choice. Each scheduled event is a time interval; no
// transition relies on drawing its first/last frame.
export class ExpressionClock {
  constructor(personality = {}, {seed = Math.random() * 4294967296, clock = Date.now} = {}) {
    this.clock = clock
    this.origin = this.now = clock()
    this.calm = personality.calm ?? .5
    this.curiosity = personality.curiosity ?? .5
    this.activity = personality.activity ?? .5
    this.affinity = personality.affinity ?? .5
    this.blinkDice = stream(seed ^ 0x5e073165)
    this.glanceDice = stream(seed ^ 0x367abc92)
    this.pointerDice = stream(seed ^ 0x2132f48a)
    this.blink = this.nextBlink(0)
    this.glance = this.nextGlance(0)
    this.reset()
  }
  time() {
    this.now = Math.max(this.now, this.clock())
    return (this.now - this.origin) / 1000
  }
  nextBlink(t) {
    const r = this.blinkDice
    const gap = 2.15 + 1.5 * this.calm + r() * 3.9 + (r() < .14 ? 4.8 : 0)
    const variation = r()
    const slow = variation < .095 + .15 * this.calm
    const double = !slow && variation > .93 - this.activity * .084
    const duration = (slow ? .51 : .217) + .085 * r()
    const at = t + gap, repeat = double ? duration + .105 + .083 * r() : 0
    return {at, duration, repeat, slow, finish: at + duration + repeat}
  }
  nextGlance(t) {
    const r = this.glanceDice
    const at = t + (7.5 + r() * 16 + (r() < .25 ? 13 : 0)) * (1.18 - .46 * this.curiosity)
    const x = (.44 + .44 * r()) * (r() > .5 ? 1 : -1)
    const y = r() * 1.16 - .74
    const span = 1.44 + r() * (1.1 + 1.8 * this.calm)
    return {at, x, y, span, finish: at + span}
  }
  reset() {
    this.pointer = null
    this.avoidUntil = 0
    this.touch = null
    this.relief = null
    this.serial = null
  }
  track(x = 0, y = 0, bond = 0) {
    const t = this.time()
    if (!Number.isFinite(x) || !Number.isFinite(y)) return false
    if (Math.hypot(x, y) < .035) {
      if (this.pointer) this.pointer.until = Math.min(this.pointer.until, Math.max(t + .19, this.pointer.at + .57))
      return false
    }
    if (this.pointer && t < this.pointer.until) {
      // A short saccade settles at the target. Small motion within the same
      // fixation area doesn't restart the ears and doesn't drive the nose.
      const p = this.pointer
      if (Math.hypot(p.x - x, p.y - y) > .15) {
        const mix = ease(t, p.retarget, p.retarget + .13)
        p.fromX += (p.x - p.fromX) * mix
        p.fromY += (p.y - p.fromY) * mix
        p.x = signed(x); p.y = signed(y); p.retarget = t
      }
      return true
    }
    if (t < this.avoidUntil) return false
    const r = this.pointerDice
    if (r() > .54 + .31 * this.curiosity + .14 * bond) {
      this.avoidUntil = t + .9 + 1.6 * r()
      return false
    }
    const until = t + 1.6 + r() * 1.65 + bond * .75
    this.pointer = {at: t, until, retarget: t, x: signed(x), y: signed(y), fromX: signed(x), fromY: signed(y)}
    this.avoidUntil = until + .67 + 1.82 * r()
    return true
  }
  sample(cue, {started, seconds = 1.6, bond = 0, focus = false, edge = 0, preview = false} = {}) {
    if (authoredOnly(cue, preview)) {
      this.reset()
      return null
    }
    const t = this.time(), {key, reason, quiet, emotion} = cue
    const at = Number.isFinite(started) ? (started - this.origin) / 1000 : t
    const age = Math.max(0, t - at)
    const local = !focus && key === 'idle'
    const touching = key === 'touch_head'
    if (this.serial !== cue.serial) {
      this.serial = cue.serial
      const resting = quiet && local && reason === 'rest'
      if (!resting) {
        this.touch = touching ? {at, seconds} : null
        this.relief = key === 'settle' ? {at, seconds} : null
      }
      if (!local || reason === 'settings' || reason === 'clear') this.pointer = null
    }
    // Skip complete intervals on wake without restarting an interrupted gesture.
    while (t > this.blink.finish) this.blink = this.nextBlink(this.blink.finish)
    while (t > this.glance.finish) this.glance = this.nextGlance(this.glance.finish)
    const b = this.blink, g = this.glance
    const close = dt => beat(dt / b.duration, 0, .34, .47, 1)
    const lid = Math.max(close(t - b.at), b.repeat ? close(t - b.at - b.repeat) : 0)
    const interest = local && this.pointer && t < this.pointer.until + .56 ? this.pointer :
      local && quiet && t >= g.at && !this.touch ? {...g, until: g.finish - .56, retarget: g.at, fromX: g.x, fromY: g.y} : null
    // Do not close the eyelids just as the gaze snaps to a new target.
    const acquiring = interest && b.at >= interest.at && b.at < interest.at + .68
    const blink = quiet && !this.touch && !acquiring ? lid : 0
    let ear = 0, glance = 0, turn = 0, x = 0, y = 0, after = 0
    if (interest) {
      const p = interest, mix = ease(t, p.retarget, p.retarget + .13)
      x = p.fromX + (p.x - p.fromX) * mix
      y = p.fromY + (p.y - p.fromY) * mix
      const k = t - p.at, end = p.until - p.at
      ear = beat(k, 0, .17, Math.min(end, .52), Math.min(end, .52) + .62)
      glance = beat(k, .154, .289, end, end + .22)
      turn = beat(k, .287, .656, end + .05, end + .56)
      after = beat(k, .59, .94, end + .16, end + .53)
    }
    const trust = clamp(bond * 1.09 + (this.affinity - .5) * .2)
    let nest = 0, warm = 0, shy = 0, meet = 0, rest = 0, release = 0
    if (this.touch) {
      const u = t - this.touch.at, s = this.touch.seconds
      nest = beat(u, s * .09, s * .36, s * .61, s + .17)
      warm = beat(u, s * .51, s * .88, s + .19, s + .81)
      shy = (1 - trust) * beat(u, .02, s * .123, s * .19, s * .42)
      meet = beat(u, s + .39, s + .64, s + 1.08 + trust * .36, s + 1.65 + trust * .36)
      release = beat(u, s + .09, s + .39, s + .83, s + 1.35)
      if (u > s + 2.02) this.touch = null
    }
    if (this.relief) {
      const u = t - this.relief.at, s = this.relief.seconds
      rest = beat(u, .09, .53, s + .09, s + 1.14)
      if (u > s + 1.14) this.relief = null
    }
    const scale = clamp(cue.energy ?? .5)
    const intent = emotion === 'pensive' || key.startsWith('thinking')
    const work = emotion === 'focused' || key.startsWith('working') || key.startsWith('tool_running')
    const ponder = intent ? ease(age, .08, .55) : 0
    const engaged = work ? ease(age, .08, .48) : 0
    const effort = (focus ? .38 : 1) * (quiet ? .55 + .57 * scale : scale)
    const swell = beat(age / seconds, .03, .21, .62, .97)
    const bright = emotion === 'bright' ? swell * scale : 0
    const concern = emotion === 'concerned' ? swell * scale * (key.endsWith('_2') ? .48 : .8) : 0
    const puzzled = key === 'touch_side' || key === 'touch_body' ? swell * (trust > .6 ? .46 : 1) : 0
    const repeat = key === 'touch_repeat' ? swell : 0
    const greet = reason === 'return' || reason === 'wake' ? swell : 0
    const tilt = (x < 0 ? -1 : 1) * ear
    const pulse = Math.sin(t * (1.36 + this.activity * .67) + .43 * Math.sin(t * .621))
    const breath = pulse * (quiet ? .43 + .5 * scale : .12 * scale)
    const doze = b.slow && quiet && !intent && !work && !this.touch && !interest ? beat(t - b.at, -.36, .02, b.duration, b.duration + .58) : 0
    const lookX = x * (glance - .39 * turn) - .29 * ponder + .31 * meet - .39 * shy + .27 * puzzled
    const lookY = y * (glance - .39 * turn) - .49 * ponder + .38 * engaged - .33 * meet + .48 * concern
    const attention = Math.max(ear, glance, turn, meet)
    const glow = .15 * bright + .125 * attention + .05 * greet + .079 * nest + .023 * breath - .127 * doze - .13 * concern
    const open = 1 + effort * (.19 * attention - .22 * ponder - .14 * engaged - .245 * concern -
      .49 * rest - .46 * warm + .11 * greet - .18 * doze + .08 * puzzled)
    const mood = shy > .3 ? 'shy' : nest > .1 ? 'content' : warm > .05 || rest > .05 ? 'relieved' :
      meet > .06 || greet ? 'expectant' : bright || repeat ? 'happy' : concern ? 'downcast' : puzzled || intent ? 'puzzled' :
      work ? 'focused' : doze ? 'drowsy' : attention ? 'curious' : emotion
    return {
      t, age, mood, blink, open, glow, effort, breath, nest, warm, meet, rest, release, trust, shy, ponder, engaged, puzzled,
      ear, attention, tilt, turn, after, bright, concern, greet, repeat,
      x: signed(lookX), y: signed(lookY),
      yaw: signed((x * turn + (reason === 'edge' ? edge * swell : 0)) * (.78 + .22 * trust) + .31 * meet - .39 * shy - .17 * ponder),
      pitch: signed(y * turn - .35 * meet - .37 * ponder + .28 * engaged - .33 * nest * trust + .37 * shy + .57 * rest),
      roll: signed(-.84 * x * turn + .62 * ponder + .35 * warm + .51 * puzzled - .29 * shy + .23 * rest),
      lift: .017 * nest * trust + .009 * warm - .013 * shy,
      skew: .16 * tilt + .15 * ponder + .18 * puzzled - .095 * concern,
      brow: .94 * ear + .37 * turn - .37 * engaged - .46 * rest + .52 * puzzled - .31 * warm + .48 * greet,
    }
  }
}
