import { spawn } from 'node:child_process'
import { EventEmitter } from 'node:events'
import { realpathSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

// Resolve through the profile's pnpm link even with --preserve-symlinks.
const bundle = dirname(realpathSync(fileURLToPath(import.meta.url)))
const defaultExe = join(bundle, '..', 'Orbit.exe')
const envKeys = new Set([
  'APPDATA', 'LOCALAPPDATA', 'USERPROFILE', 'USERNAME', 'SYSTEMROOT', 'WINDIR', 'PROGRAMDATA',
  'PROGRAMFILES', 'PROGRAMFILES(X86)', 'TEMP', 'TMP', 'HOMEDRIVE', 'HOMEPATH', 'COMSPEC',
  'NUMBER_OF_PROCESSORS', 'PROCESSOR_ARCHITECTURE', 'LANG', 'OS'
])

/** One inherited anonymous pipe pair per host. No server or persistent access token. */
export class Desktop extends EventEmitter {
  #child
  #ready = false
  #closed = false
  #restart
  #delay = 1000
  #failures = 0

  constructor(executable = defaultExe, args = ['--host-stdio']) {
    super()
    this.executable = executable
    this.args = args
  }

  start() {
    if (this.#closed || this.#child) return
    const env = Object.fromEntries(Object.entries(process.env).filter(([k]) => envKeys.has(k.toUpperCase())))
    const child = spawn(this.executable, this.args, {
      cwd: dirname(this.executable), windowsHide: true, shell: false,
      env, stdio: ['pipe', 'pipe', 'ignore']
    })
    this.#child = child
    const startup = setTimeout(() => finish(true), 20_000)
    startup.unref()
    let stable
    const finish = (failed) => {
      if (this.#child !== child) return
      clearTimeout(startup)
      clearTimeout(stable)
      this.#child = undefined
      this.#ready = false
      this.emit('disconnect')
      if (!failed || this.#closed) return
      child.kill()
      if (++this.#failures > 5) {
        this.emit('unavailable')
        return
      }
      this.#restart = setTimeout(() => this.start(), this.#delay)
      this.#restart.unref()
      this.#delay = Math.min(this.#delay * 2, 30_000)
    }
    child.on('error', () => finish(true))
    child.on('exit', code => finish(code !== 0))
    child.stdin.on('error', () => finish(true))
    child.stdout.on('error', () => finish(true))
    child.stdout.setEncoding('utf8')
    let tail = ''
    child.stdout.on('data', chunk => {
      if (this.#child !== child || this.#closed) return
      const lines = (tail + chunk).split('\n')
      tail = lines.pop()
      if (tail.length > 16_384) return finish(true)
      for (const line of lines) {
        if (line.length > 16_384) return finish(true)
        let item
        try { item = JSON.parse(line) } catch { continue }
        if (item?.type === 'ready' && !this.#ready) {
          clearTimeout(startup)
          this.#ready = true
          // A renderer can reach ready and still crash during asset loading.
          // A short-lived child must consume the same finite restart budget.
          stable = setTimeout(() => {
            this.#delay = 1000
            this.#failures = 0
          }, 60_000)
          stable.unref()
          this.emit('ready')
        } else if (this.#ready && item?.command) this.emit('command', item)
      }
    })
  }

  get ready() { return this.#ready && this.#child?.stdin.writable }

  send(event) {
    if (!this.ready || this.#child.stdin.writableLength > 128 * 1024) return false
    this.#child.stdin.write(JSON.stringify(event) + '\n')
    return true
  }

  close() {
    if (this.#closed) return
    this.#closed = true
    clearTimeout(this.#restart)
    const child = this.#child
    if (!child) return
    this.#ready = false
    child.stdin.end()
    const timer = setTimeout(() => child.kill(), 3000)
    timer.unref()
    child.once('exit', () => clearTimeout(timer))
  }
}
