'use strict'
const { Socket } = require('node:net')

/**
 * Main process only. Use for --host-stdio launches, never in a renderer.
 * Electron on Windows supplies an empty process.stdin even when fd 0 is
 * a real inherited pipe. Open that handle directly. No network listener.
 */
function readHost(onEvent, onDisconnect) {
  const input = new Socket({ fd: 0, readable: true, writable: false })
  const output = process.stdout
  let connected = true
  let tail = ''
  function close() {
    if (!connected) return
    connected = false
    input.destroy()
  }
  function disconnect() {
    if (!connected) return
    close()
    onDisconnect()
  }
  input.on('end', disconnect)
  input.on('error', disconnect)
  input.on('close', disconnect)
  output.on('error', disconnect)
  input.setEncoding('utf8')
  input.on('data', chunk => {
    if (!connected) return
    const lines = (tail + chunk).split('\n')
    tail = lines.pop()
    if (tail.length > 16_384) return disconnect()
    for (const line of lines) {
      if (!connected) return
      if (line.length > 16_384) return disconnect()
      let item
      try { item = JSON.parse(line) } catch { continue }
      if (item?.schema_version === 'pet.events.v1') onEvent(item)
    }
  })
  function send(command) {
    if (!connected || !output.writable || output.writableLength > 128 * 1024) return false
    const line = JSON.stringify(command)
    if (!line || line.length > 16_384) return false
    output.write(line + '\n')
    return true
  }
  return { close, send, ready: () => send({ type: 'ready' }) }
}

module.exports = { readHost }
