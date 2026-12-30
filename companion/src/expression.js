import {PropertyBinding, Vector3, Quaternion, MathUtils} from 'three'
import {ExpressionClock, authoredOnly} from '../../src/expression.mjs'

const {clamp} = MathUtils
const sideOf = i => i % 2 ? 1 : -1

// One writer per animated property. A paused "quiet" shot is intentionally a
// pose, not an owner of moving channels. Blends out of a shot keep its eye
// shapes until the mixer has returned both pupils to the rest pose.
function animatedChannels(action) {
  const channels = new Set()
  for (const track of action.getClip().tracks) channels.add(track.name)
  return channels
}

export class Expression {
  constructor(stage, {clock = stage.behavior?.clock, seed} = {}) {
    this.stage = stage
    this.spec = stage.pack.stage?.expression
    this.active = !!(this.spec && stage.head && stage.eyes?.length)
    if (!this.active) return
    this.timeline = new ExpressionClock(stage.pack.personality, {clock, seed})
    this.authored = new Set(this.spec.authoredEyes)
    this.owned = new Map(Object.values(stage.clips).map(action => [action, animatedChannels(action)]))
    const find = name => stage.model.getObjectByName(PropertyBinding.sanitizeNodeName(name))
    for (const [key, names] of Object.entries(this.spec.nodes)) this[key] = names.map(find)
    this.fadeRotation = new Quaternion()
    this.save = [...new Set([stage.head, ...stage.eyes, ...stage.fins, ...this.brows,
      ...this.smiles, ...this.cheeks, ...this.detail].filter(Boolean))].map(node => ({
      node, pos: new Vector3(), rot: new Quaternion(), size: new Vector3(),
      offset: new Vector3(), turn: new Quaternion(), gain: new Vector3()
    }))
    // The "eye" slot also paints ear strips, status lamps and gears. Isolate
    // only optical emitters so a change of gaze never flashes the entire rig.
    this.lights = new Map()
    this.meshes = new Map()
    for (const part of [...stage.eyes, ...this.smiles, ...this.brows]) part?.traverse(mesh => {
      const material = mesh.material
      if (material?.name !== 'eye' || !material.emissive || this.meshes.has(mesh)) return
      if (!this.lights.has(material)) {
        const copy = material.clone()
        copy.onBeforeCompile = material.onBeforeCompile
        copy.customProgramCacheKey = material.customProgramCacheKey
        this.lights.set(material, {copy})
        stage.materials.add(copy)
      }
      this.meshes.set(mesh, material)
      mesh.material = this.lights.get(material).copy
    })
  }

  track(x = 0, y = 0) {
    if (!this.active) return false
    const s = this.stage
    if (s.focus || s.reduced || s.motion !== 'idle' || s.cue?.key !== 'idle' ||
        authoredOnly(s.cue, s.previewExpression)) return false
    const follow = this.timeline.track(x, y, s.behavior.bond)
    if (follow) s.aim.set(x, y).clampLength(0, 1)
    else s.aim.set(0, 0)
    return follow
  }

  reset() {
    if (!this.active) return
    this.end()
    this.sample = null
    this.fromRest = false
    this.lastQuiet = false
    this.lastSerial = null
    this.timeline.reset()
    this.stage.aim.set(0, 0)
    this.stage.look.set(0, 0)
  }

  begin(dt = 0) {
    if (!this.active) return
    const s = this.stage, {cue, behavior: b} = s
    if (s.reduced || authoredOnly(cue, s.previewExpression)) return this.reset()
    if (this.open) this.end()
    if (this.revision !== undefined && this.revision !== b.revision) this.reset()
    this.revision = b.revision
    const {key, quiet} = cue
    const f = this.sample = this.timeline.sample(cue, {
      started: b.started, seconds: s.pack.motions?.[key]?.seconds ?? s.action.getClip().duration,
      bond: b.bond, focus: s.focus, edge: s.edge, preview: s.previewExpression
    })
    if (!this.timeline.pointer || f.t > this.timeline.pointer.until) s.aim.set(0, 0)
    s.look.lerp(s.aim, 1 - Math.exp(-Math.max(0, dt) * (7 + b.curiosity * 5)))
    this.open = true
    for (const v of this.save) {
      v.pos.copy(v.node.position); v.rot.copy(v.node.quaternion)
      v.size.copy(v.node.scale); v.visible = v.node.visible
    }
    for (const lamp of this.lights.values()) {
      lamp.saved = lamp.copy.emissiveIntensity
      lamp.copy.emissiveIntensity *= clamp(1 + f.glow, .72, this.spec.gain[2])
    }
    this.busy = quiet ? null : this.owned.get(s.action)
    if (cue.serial !== this.lastSerial) {
      this.fromRest = this.lastQuiet && !quiet && ['touch','edge','life'].includes(cue.reason)
      this.lastSerial = cue.serial
    }
    this.lastQuiet = quiet
    const k = s.retired?.size && cue.fade ? MathUtils.smoothstep(f.age, 0, cue.fade) : 1
    // The mixer fades the old clip, but it cannot see the previous frame's
    // gaze. Fade that offset with the outgoing idle pose on voluntary actions
    // only. Never carry it through a request or an authored-only preview.
    if (this.fromRest && k < 1) {
      for (const v of this.save) {
        v.node.position.addScaledVector(v.offset, 1 - k)
        v.node.quaternion.multiply(this.fadeRotation.identity().slerp(v.turn, 1 - k))
        v.node.scale.x *= 1 + (1 - k) * v.gain.x
        v.node.scale.y *= 1 + (1 - k) * v.gain.y
        v.node.scale.z *= 1 + (1 - k) * v.gain.z
      }
    }
    const {head, reaction: [yaw, pitch, nod, tilt]} = s
    if (this.free(head)) {
      head.rotateY(yaw * f.yaw * k)
      head.rotateX((pitch * f.pitch + nod * f.breath * .26) * k)
      head.rotateZ(tilt * f.roll * k)
    }
    if (this.free(head, 'position') && (f.lift || f.shy || f.nest)) {
      head.position.y += f.lift * k
      head.position.z += (.031 * f.nest * f.trust - .038 * f.shy) * k
    }
    if (quiet || !this.authored.has(key)) this.face(f, k)
    this.secondary(f, k)
    if (quiet) {
      for (const v of this.save) {
        v.offset.subVectors(v.node.position, v.pos)
        v.turn.copy(v.rot).invert().multiply(v.node.quaternion)
        v.gain.set(v.size.x ? v.node.scale.x / v.size.x - 1 : 0,
          v.size.y ? v.node.scale.y / v.size.y - 1 : 0, v.size.z ? v.node.scale.z / v.size.z - 1 : 0)
      }
    }
  }

  free(node, path = 'quaternion') {
    return node && !this.busy?.has(node.name + '.' + path)
  }

  face(f, k) {
    const {style, travel: [dx, dy, slope], gain: [floor, ceiling]} = this.spec
    const radial = style === 'aperture'
    const {eyes} = this.stage
    // Preserve all author-controlled smile, wink and alternate eye shapes
    // during a cross-fade. Never divide by a tiny animated eye scale.
    if (this.stage.retired?.size && (this.smiles.some(o => o?.scale.x > .03) ||
        eyes.some(o => o.scale.y < .47))) return
    for (let i = 0; i < eyes.length; ++i) {
      const eye = eyes[i], side = (style === 'brake' || style === 'fluke' ? -1 : 1) * sideOf(i)
      const stagger = style === 'sync' ? .16 * Math.sin(9.8 * f.t + i * Math.PI) * f.attention : 0
      const extra = style === 'fluke' ? -.12 * f.after : style === 'shell' ? -.19 * f.release : 0
      const aperture = clamp((f.open + (radial ? 0 : side * f.skew + stagger) + extra) *
        (1 - (radial ? .47 : .91) * f.blink), floor, ceiling)
      if (this.free(eye, 'scale')) {
        const value = 1 + (aperture - 1) * k
        if (radial) {
          const radius = Math.sqrt(Math.abs(eye.scale.x * eye.scale.y))
          eye.scale.x = MathUtils.lerp(eye.scale.x, radius, k) * value
          eye.scale.y = MathUtils.lerp(eye.scale.y, radius, k) * value
        } else {
          eye.scale.y *= value
          eye.scale.x *= 1 + k * (.084 * f.blink + .08 * f.warm + .043 * f.attention)
        }
      }
      if (this.free(eye, 'position')) {
        const x = dx * f.x * k, y = -dy * f.y * k
        eye.position.x += x
        eye.position.y += y
        eye.position.z -= side * x * slope
      }
      const brow = this.brows[i]
      if (this.free(brow, 'position')) {
        brow.position.y += k * (.043 * f.brow + .018 * side * f.skew - .035 * f.blink)
        brow.position.x += .47 * dx * k * f.x
      }
      if (this.free(brow)) brow.rotateZ(k * (side * (.12 * f.ponder - .11 * f.brow - .11 * f.concern) + .26 * f.skew))
      const cheek = this.cheeks[i]
      if (this.free(cheek, 'scale')) cheek.scale.y *= 1 + k * (.27 * f.warm + .21 * f.meet)
      if (this.free(cheek, 'position')) cheek.position.z += k * (.018 * f.warm + .01 * f.meet)
    }
  }

  secondary(f, k) {
    const {fins} = this.stage, d = this.detail
    const x = (o, n) => { if (this.free(o)) o.rotateX(n * k) }
    const z = (o, n) => { if (this.free(o)) o.rotateZ(n * k) }
    const sway = f.breath * .052
    switch (this.spec.style) {
      case 'receiver':
        for (let i = 0; i < 2; ++i) {
          const side = sideOf(i)
          const lead = (.20 + .14 * side * f.tilt) * f.ear
          z(fins[i], -side * (lead + .15 * f.warm + .27 * f.rest + .095 * f.ponder) + sway)
          x(fins[i], .134 * f.ear - .12 * f.warm - .09 * f.rest)
        }
        x(fins[2], -.22 * f.turn - .18 * f.meet + .095 * f.rest + sway)
        break
      case 'treads':
        z(fins[0], -.105 * f.tilt + sway)
        x(fins[1], .08 * f.after - .07 * f.release)
        for (const [i, digit] of d.entries()) x(digit, -sideOf(i) * (.14 * f.after + .19 * f.release + .087 * f.rest))
        break
      case 'foil':
        for (let i = 0; i < 2; ++i) {
          const a = f.t * 1.39 - .53 * i
          z(fins[i], sideOf(i) * (.064 * Math.sin(a) + .135 * f.warm - .091 * f.turn))
          z(d[i], sideOf(i) * (-.057 * Math.sin(a - .72) - .15 * f.release + .084 * f.after))
        }
        z(fins[2], .068 * Math.sin(f.t * 1.39 - 1.07) + .11 * f.roll)
        break
      case 'sync':
        for (const [i, ear] of fins.entries()) {
          const sync = .5 + .5 * Math.sin(f.t * 9.8 - i * 2.4)
          x(ear, .13 * sync * f.attention + sway)
          if (this.free(ear, 'position')) ear.position.y += .025 * k * sync * f.attention
        }
        break
      case 'sneak':
        z(fins[0], .123 * f.roll + sway)
        x(fins[1], .137 * f.after + sway)
        this.curlArms(d, .27 * f.after + .18 * f.release, k)
        break
      case 'crest':
        x(fins[0], -.26 * f.turn + .13 * f.ear + sway)
        x(fins[1], .12 * f.after)
        d.forEach((p, i) => x(p, -.19 * f.turn + .12 * f.ear - sideOf(i) * .088 * f.tilt))
        break
      case 'shell':
        x(fins[0], .14 * f.warm + .09 * f.ear + sway)
        x(fins[1], .17 * f.warm + .12 * f.turn + sway)
        x(d[0], -.09 * f.meet + .07 * f.turn)
        for (let i = 1; i < d.length; ++i) {
          const paw = d[i]
          if (this.free(paw, 'position')) {
            const reach = .05 * k * (i === 1 ? f.meet : .38 * f.meet)
            paw.position.z += reach; paw.position.y += .37 * reach
          }
        }
        break
      case 'aperture':
        for (const [i, part] of [fins[0], ...d, fins[1]].entries()) {
          if (!this.free(part, 'position')) continue
          const a = Math.PI / 6 + i * Math.PI / 3
          const radius = .062 * f.turn + .028 * Math.sin(f.t * 1.86 - a) + .047 * f.blink + .044 * f.rest
          part.position.x += Math.sin(a) * k * radius
          part.position.y += Math.cos(a) * k * radius
        }
        break
      case 'fluke':
        for (let i = 0; i < 2; ++i) {
          z(fins[i], sideOf(i) * (.11 * f.turn + sway))
          z(fins[i + 2], sideOf(i) * (.13 * f.after + .09 * f.release + .03 * Math.sin(f.t * 1.74 - .8)))
        }
        x(d[0], .1 * f.after + .113 * f.release)
        break
      case 'brake':
        for (let i = 0; i < 2; ++i) {
          z(d[i], .112 * f.tilt + sway)
          x(fins[i], sideOf(i) * .07 * f.after)
        }
        break
      case 'orbits':
        for (let i = 0; i < 2; ++i) {
          z(fins[i], sideOf(i) * clamp(.095 * f.brow + .037 * f.breath, -.11, .11))
          z(d[i], sideOf(i) * clamp(.074 * f.after - .083 * f.release + .046 * Math.sin(f.t * 1.23 - i * .8), -.15, .15))
        }
        break
    }
  }

  // These short arms are sibling joints in plate space rather than a chain.
  // Pivot each distal link around the preceding cup, including its translation.
  curlArms(d, curl, k) {
    if (!curl || d.length !== 6 || d.some(o => !this.free(o) || !this.free(o, 'position'))) return
    for (let i = 0; i < d.length; i += 3) {
      for (let j = i + 2; j >= i; --j) {
        const pivot = d[j].position, angle = sideOf(i) * k * curl * (1 + (j - i) * .54)
        const c = Math.cos(angle), s = Math.sin(angle)
        for (let m = j; m < i + 3; ++m) {
          const p = d[m].position, x = p.x - pivot.x, z = p.z - pivot.z
          p.x = pivot.x + c * x + s * z; p.z = pivot.z + c * z - s * x
          d[m].rotateOnWorldAxis(up, angle)
        }
      }
    }
  }

  end() {
    if (!this.open) return
    for (const v of this.save) {
      v.node.position.copy(v.pos); v.node.quaternion.copy(v.rot)
      v.node.scale.copy(v.size); v.node.visible = v.visible
    }
    for (const lamp of this.lights.values()) lamp.copy.emissiveIntensity = lamp.saved
    this.open = false
  }

  close() {
    if (!this.active) return
    this.reset()
    for (const [mesh, material] of this.meshes) mesh.material = material
    for (const {copy} of this.lights.values()) {
      this.stage.materials.delete(copy)
      copy.dispose()
    }
    this.meshes.clear(); this.lights.clear()
    this.active = false
  }
}

const up = new Vector3(0, 1, 0)
