// No host objects enter the view. Only named, bounded fields survive normalization.
const TYPES = new Set([
  'session.started', 'session.sleep', 'run.started', 'agent.thinking',
  'tool.started', 'tool.progress', 'tool.finished', 'run.succeeded', 'run.failed',
  'connection.changed', 'approval.requested', 'approval.resolved', 'input.requested', 'input.resolved'
])
const text = (s, n = 128) => typeof s === 'string' && s.length > 0 && s.length <= n &&
  s === s.trim() && !/[\p{Cc}\p{Cf}\p{Zl}\p{Zp}]/u.test(s) ? s : null

function optionsFor(items) {
  if (!Array.isArray(items) || items.length < 2 || items.length > 3) return []
  const options = items.map(o => ({ id: text(o?.id, 64), label: text(o?.label, 24) }))
  if (!options.every(o => o.id && o.label) ||
      new Set(options.map(o => o.id)).size !== options.length ||
      new Set(options.map(o => o.label)).size !== options.length) return []
  return options
}

export function normalizeDshEvent(e) {
  const sid = text(e?.session?.session_id, 256), id = text(e?.event_id), type = e?.type
  if (e?.schema_version !== 'pet.events.v1' || !id || !sid || !TYPES.has(type) ||
      !Number.isSafeInteger(e.sequence) || e.sequence < 0) return null
  const p = e.payload ?? {}, event = { id, sid, type, seq: e.sequence }
  if (type.endsWith('.requested')) {
    const approval = type === 'approval.requested', q = p[approval ? 'approval' : 'choice']
    const requestId = text(q?.request_id), expires = text(q?.expires_at, 64)
    if (!requestId || !expires) return null
    const deadline = Date.parse(expires)
    if (!Number.isFinite(deadline)) return null
    const options = optionsFor(q.options)
    const validRisk = ['low', 'medium'].includes(q.risk)
    const validApproval = validRisk && options.length === 2 &&
      options.some(o => o.id === 'approve') && options.some(o => o.id === 'reject')
    const hostOnly = !options.length || (approval && !validApproval) ||
      (q.requires_host_confirmation !== undefined && q.requires_host_confirmation !== false) || !text(q.summary, 80)
    event.prompt = {
      sid, requestId, approval, deadline, risk: validRisk ? q.risk : 'unknown', hostOnly,
      summary: !hostOnly ? q.summary : approval ? '请在 dsh 中核对权限范围并处理。' : '请在 dsh 中查看并回答完整问题。',
      options: hostOnly ? [] : approval
        ? [{ id: 'reject', label: '拒绝' }, { id: 'approve', label: '仅允许一次' }]
        : options
    }
  } else if (type.endsWith('.resolved')) {
    const approval = type === 'approval.resolved'
    if (!text(p.request_id) || (approval && !['approve', 'reject', 'cancel'].includes(p.decision)) ||
        (!approval && p.option_id != null && !text(p.option_id, 64))) return null
    event.requestId = p.request_id
    event.approved = approval && p.decision === 'approve'
    event.rejected = approval && p.decision === 'reject'
  } else if (type === 'connection.changed') {
    if (typeof p.online !== 'boolean') return null
    event.online = p.online
  }
  return event
}

export function makeResponse(q, id, now = Date.now()) {
  if (!q || q.sent || q.hostOnly || !Number.isFinite(q.deadline) || !Number.isFinite(now) ||
      now >= q.deadline || !text(q.sid, 256) || !text(q.requestId) || !text(id, 64) ||
      !Array.isArray(q.options) || !q.options.some(o => o?.id === id) ||
      (q.approval && !['approve', 'reject'].includes(id))) return null
  return {
    schema_version: 'pet.commands.v1', command_id: crypto.randomUUID(), session: { session_id: q.sid },
    command: q.approval ? 'approval.respond' : 'choice.respond', request_id: q.requestId,
    ...(q.approval ? { decision: id } : { option_id: id }), sent_at: new Date(now).toISOString()
  }
}
