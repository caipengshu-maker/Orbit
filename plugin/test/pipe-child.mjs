import { createInterface } from 'node:readline'

if (process.env.ORBIT_SHOULD_NOT_INHERIT) process.exit(2)
process.stdout.write('{"type":"ready"}\n')
for await (const line of createInterface({ input: process.stdin })) {
  const { payload: { choice }, session } = JSON.parse(line)
  const reply = { command: 'choice.respond', session, request_id: choice.request_id, option_id: choice.options[1].id }
  const bytes = Buffer.from(JSON.stringify(reply) + '\n')
  const split = bytes.indexOf(Buffer.from('测')) + 1
  process.stdout.write(bytes.subarray(0, split))
  setImmediate(() => process.stdout.write(bytes.subarray(split)))
}
